# Cactus on Park Lane in Kirkland as it was rebuilt in 2016, after photographs of it. On the left the bar comes out of the wall in a deep round: a glued top of red-brown wood, tile with stars between posts of walnut, high stools in red
# buttoned leather with brass nails; behind it the old carved cabinet with a horseshoe arch and beaten copper in it, under a lamp of dark beads and a skylight. On the right round booths in brick red before a screen of pierced copper.
# Far end: a wall pressed like old tin, orange red, over boards of walnut, with arched mirrors in it. All other walls are walnut tiles cut like Moorish lanterns. Outside: a taupe front, a gray awning, black windows, a string of red lights.
import math, json
import dining as D, parts as P, xkit as X
from parts import At, own
from mathutils import Vector, noise

SX = 33.4      # where the middle of the room is along the side of the house (3: the one on Park Lane), from its left end as seen from the street
DX = 0.95; WALL = 0.24      # the middle of the door
ROOM = dict(w=13.4, d=13.2, h=3.75, front=dict(glass=[-6.15, 6.15], sill=0.0, head=3.02, door=[DX - 0.52, DX + 0.52], hinge='r', wall=WALL, own=True, awn=1.3, at=dict(b='107363945', wall=3, s=SX), cuts=[[3, SX - 6.9, SX + 6.9, 5.35]]),
            panes=[dict(a=[b, 0.0], b=[a, 0.0], z0=0.80, z1=2.92) for a, b in ((-6.06, -4.60), (-4.52, -3.06), (-2.98, -1.52), (-1.44, 0.02), (1.88, 3.24), (3.32, 4.66), (4.74, 6.08))] + [dict(a=[1.80, 0.0], b=[0.10, 0.0], z0=2.30, z1=2.92)])
GAIN = 3.5
LOOKS = [dict(id='house', suits=['mexican'])]


def build(K):
    W, H, r = K.w / 2, K.h, K.rnd; A0 = At(K); K.kept['front'] = 1; cs, sn = math.cos, math.sin; lamp0 = K.lamp
    K.lamp = lambda kind, x, y, z, lm=800, k=2900, **q: lamp0(kind, x, y, z, lm=lm * GAIN, k=2650 + (k - 2300) * 0.7, **q)      # (the numbers below say how the lamps are to each other; how bright all of it is was set by the photographs)
    nut = K.mat('wood_walnut', tint='#ad8664'); nutd = K.mat('wood_walnut', tint='#7f5d47'); carve = K.mat('wall_pressed', tint='#55392a', plain=1, size=0.34, rough=0.9, bump=1.5); staves = K.mat('butcher_block', tint='#b5683c', coat=0.7, rough=0.5); lant = K.mat('wood_lanterns', tint='#bbb4b4'); red = K.mat('leather', tint='#9c3a35'); redb = K.mat('leather_buttoned', tint='#a8423b', size=0.54, bump=1.3); brick = K.mat('leather', tint='#b24a3e'); brickb = K.mat('leather_buttoned', tint='#ba5042', bump=1.5); blk = K.mat('leather', tint='#1d1b1b'); blkb = K.mat('leather_buttoned', tint='#262323')
    black = K.paint('#151516', 0.42, name='black'); iron = K.paint('#1b1a1a', 0.5, 0.6, name='iron'); brass = K.paint('#b08a4c', 0.28, 1.0, name='brass_'); steel = K.mat('steel_brushed'); stars = K.mat('tile_stars'); floor = K.mat('tile_black'); press = K.mat('wall_pressed', size=0.42); copper = K.mat('copper', tint='#a5603f', rough=1.4); pierced = K.mat('metal_pierced', tint='#c29180', metal=0.6, alpha=1, two=1); piercedk = K.mat('metal_pierced', tint='#cfc9be', metal=0.45, alpha=1, two=1, id='pierced_k'); white = K.paint('#e9e6df', 0.75); stone = K.mat('marble_dark'); warm = K.glow('#ffb765', 4); cream = K.glow('#ffd9a0', 2.0); glass = K.glass(); ochre = K.mat('plaster_lime', tint='#d08a34')

    # ============================================================= the outside: taupe paint, a gray awning, black windows that fold away, red lights on a string
    YO = -WALL; taupe = K.mat('plaster', tint='#82786c', glow=0.9); trim = K.mat('plaster', tint='#756b60', glow=0.9); canvas = K.mat('canvas', tint='#5b5f69', glow=0.5); boards = K.paint('#1c1a19', 0.7, name='boards_')
    def outside():
        A = At(K, 0, YO); P.wall(A, 'house', -6.9, 6.9, 5.35, taupe, [(-6.2, 6.2, 0, 3.04)], solid=False)
        for x in (-6.9, -6.42, 6.42, 6.9): s = 1 if x < 0 else -1; A.box('pilaster', x if abs(x) > 6.5 else x - 0.0, -0.075, 0, (x + s * 0.46) if abs(x) > 6.5 else x + s * 0.20, 0, 5.05 if abs(x) > 6.5 else 3.04, trim, 0.006, 2)
        A.box('band', -6.9, -0.10, 4.78, 6.9, 0, 5.05, trim, 0.008, 0); P.along(A, 'cornice', -6.9, 6.9, 5.05, [[0, 0], [0, 0.10], [0.04, 0.15], [0.17, 0.19], [0.24, 0.24], [0.30, 0.24], [0.30, 0]], trim); A.box('cap', -6.95, -0.26, 5.35, 6.95, 0.0, 5.39, K.paint('#4c4f55', 0.5, 0.5), 0.004)
        for x in (-4.3, -2.15, 0.0, 2.15, 4.3): A.box('batten', x - 0.04, -0.035, 3.80, x + 0.04, 0, 4.78, trim, 0.004, 2)
        # the awning: a sheet of canvas on a frame, a straight valance before it, open at the sides below
        y1, z0, z1 = -1.28, 3.02, 3.78; n = 20
        for a, b in ((-6.35, 6.35),):
            V = [(a + (b - a) * i / n, y1 * t, z1 + (z0 + 0.10 - z1) * t - 0.018 * math.sin(math.pi * t) - (0.010 * math.sin(i * 0.9) * t)) for t in (0, 0.25, 0.5, 0.75, 1) for i in range(n + 1)]; F = [(j * (n + 1) + i + n + 1, j * (n + 1) + i + n + 2, j * (n + 1) + i + 1, j * (n + 1) + i) for j in range(4) for i in range(n)]; A.mesh('awning', V, F, canvas, smooth=True); A.mesh('awning_u', [(x, y, z - 0.004) for x, y, z in V], [f[::-1] for f in F], K.mat('canvas', tint='#8a6a62', glow=0.5), smooth=True, tone=[0.10 + 0.75 * t ** 3 for t in (0, 0.25, 0.5, 0.75, 1) for i in range(n + 1)])
            V = [(a + (b - a) * i / (n * 3), y1 + 0.006 * math.sin(i * 0.7) * (0.12 - z) / 0.3, z0 + z) for z in (0.10, -0.06, -0.20) for i in range(n * 3 + 1)]; m = n * 3 + 1; F = [(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for j in range(2) for i in range(n * 3)]; A.mesh('valance', V, F, canvas, smooth=True); A.mesh('valance_b', [(x, y + 0.004, z) for x, y, z in V], [f[::-1] for f in F], canvas, smooth=True)
            for x, s in ((a, 1), (b, -1)): t = [(x, 0, z1), (x, y1, z0 + 0.10), (x, y1, z0 - 0.20), (x, 0, z0 + 0.42)]; A.mesh('awning_s', t, [(3, 2, 1, 0) if s > 0 else (0, 1, 2, 3)], canvas); A.mesh('awning_si', [(p[0] + 0.004 * s, p[1], p[2]) for p in t], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], canvas)
            for i in range(6): x = a + 0.05 + (b - a - 0.1) * i / 5; A.pipe('stay', [(x, 0, z0 + 0.36), (x, y1 + 0.03, z0 + 0.06)], 0.014, iron, 6, 1); A.pipe('stay', [(x, 0, z1 - 0.04), (x, y1 + 0.03, z0 + 0.07)], 0.014, iron, 6, 1)
            A.pipe('bar', [(a, y1 + 0.03, z0 + 0.07), (b, y1 + 0.03, z0 + 0.07)], 0.015, iron, 6, 1)
        # the name over it, and once more on a board that hangs out under the awning. By night the letters shine on the wall behind them, the red lights on the cloth over them
        X.wash(A, 'washed', -2.10, 2.10, 3.82, 4.76, -0.012, taupe, lambda a, c: 0.9 * math.exp(-(max(0.0, abs(a) - 0.75) / 0.55) ** 2) * math.exp(-((c - 4.30) / 0.36) ** 2), 28, 10)
        ivory = K.paint('#efe7d6', 0.45); X.letters(A, 'CACTUS', 'bebas_neue', 0.86, 0.0, -0.05, 4.02, 0.06, K.glow('#fff3dd', 1.0), K.paint('#8d8578', 0.6), 0.012, 3, 1.08); [A.box('pin', x - 0.008, -0.05, 4.2, x + 0.008, 0, 4.216, iron, 0) for x in (-0.95, 0.0, 0.95)]
        Q = At(K, DX + 1.35, YO); Q.box('blade', -0.02, -0.98, 2.42, 0.02, -0.16, 2.78, ivory, 0.004); Q.pipe('hang', [(0, 0, 2.86), (0, -1.02, 2.86)], 0.012, iron, 6, 1); [Q.pipe('chain', [(0, y, 2.86), (0, y, 2.78)], 0.005, iron, 4, 1) for y in (-0.85, -0.3)]
        for sd in (90, 270): X.letters(At(K, DX + 1.35 + (0.021 if sd == 90 else -0.021), YO - 0.57, sd), 'CACTUS', 'bebas_neue', 0.27, 0.0, 0.0, 2.51, 0.002, K.paint('#5a2a20', 0.5), None, 0.002, 2)
        # windows: black steel, each leaf with a bar across; black boards under them; a door with glass
        for a, b, z0_, z1_ in ((-6.2, 6.2, 2.94, 3.04), (-6.2, DX - 0.85, 0.72, 0.80), (DX + 0.85, 6.2, 0.72, 0.80), (-6.2, -6.08, 0, 2.94), (6.08, 6.2, 0, 2.94)): A.box('frame', a, 0.07, z0_, b, 0.19, z1_, black, 0.004)
        for x in (-4.56, -3.02, -1.48, 0.06, 1.84, 3.28, 4.70): A.box('mull', x - 0.04, 0.075, 0.0 if x in (0.06, 1.84) else 0.72, x + 0.04, 0.185, 2.94, black, 0.004, None, (0, 0))
        for a, b in ((-6.08, -4.60), (-4.52, -3.06), (-2.98, -1.52), (-1.44, 0.02), (1.88, 3.24), (3.32, 4.66), (4.74, 6.08)): A.box('muntin', a, 0.11, 2.30, b, 0.15, 2.33, black, 0.002); A.box('muntin', (a + b) / 2 - 0.014, 0.112, 2.33, (a + b) / 2 + 0.014, 0.148, 2.94, black, 0.002, None, (0, 0))
        A.box('transom', 0.10, 0.08, 2.20, 1.80, 0.18, 2.30, black, 0.004); [A.box('jamb', *q, black, 0.004) for q in ((0.10, 0.08, 0, 0.43, 0.18, 2.20), (1.47, 0.08, 0, 1.80, 0.18, 2.20))]
        for a, b in ((-6.08, -4.60), (-4.52, -3.06), (-2.98, -1.52), (-1.44, 0.02), (1.88, 3.24), (3.32, 4.66), (4.74, 6.08)): A.face('pane', a, 0.80, b, 2.94, 0.13, glass)
        A.face('pane', 0.10, 2.30, 1.80, 2.94, 0.13, glass)
        for a, b in ((-6.2, 0.10), (1.80, 6.2)):
            A.box('sill', a, 0.02, 0.68, b, 0.10, 0.725, black, 0.004)
            for i in range(5): z = 0.10 + i * 0.116; A.box('board', a, 0.075, z, b, 0.10, z + 0.113, boards, 0.003, 0)
            A.box('foot', a, 0.05, 0, b, 0.12, 0.10, K.paint('#6d6a66', 0.85), 0.004)
        A.box('step', -0.1, -0.10, -0.05, 2.0, 0.25, 0.0, K.paint('#8a8782', 0.8), 0.006)
        # red lights along the inside of the valance and up one side: small peppers of glass on a wire
        pep = K.glow('#ff2a12', 1.8); pts = [(-6.2 + 12.4 * i / 52, -1.16 + 0.02 * math.sin(i * 1.7), 2.86 - 0.05 * abs(math.sin(i * math.pi / 6.5))) for i in range(53)]; A.pipe('wire', pts[::2], 0.004, iron, 4, 1)
        for i, (x, y, z) in enumerate(pts): A.turn('pepper', [[0.0, -0.088], [0.008, -0.070], [0.015, -0.040], [0.014, -0.018], [0.005, -0.006]], x, y, z, pep, 6); A.turn('stalk', [[0.007, -0.010], [0.004, 0.006]], x, y, z, iron, 5)
    X.front(K, outside)
    def door(A):      # hinged on the right as seen from the street: black steel and glass, a long bar to pull
        w, h = 1.034, 2.19
        for q in ((-w, 0, 0.01, -w + 0.09, 0.05, h), (-0.09, 0, 0.01, 0, 0.05, h), (-w + 0.09, 0, 0.01, -0.09, 0.05, 0.28), (-w + 0.09, 0, h - 0.10, -0.09, 0.05, h), (-w + 0.09, 0.004, 0.98, -0.09, 0.046, 1.04)): A.box('stile', *q, black, 0.004)
        A.face('pane', -w + 0.09, 0.28, -0.09, h - 0.10, 0.025, glass)
        for y in (-0.055, 0.105): A.pipe('pull', [(-w + 0.045, y, 0.80), (-w + 0.045, y, 1.55)], 0.014, brass, 10, 1); [A.pipe('post', [(-w + 0.045, y, z), (-w + 0.045, 0.0 if y < 0 else 0.05, z)], 0.009, brass, 6, 1) for z in (0.90, 1.45)]
    X.leaf(K, 'door', DX + 0.517, -0.115, 0.0, door)

    # ============================================================= the shell inside
    q = lambda n, v, m: K.add(n, v, [(0, 1, 2, 3)], m); up = lambda n, x0, y0, x1, y1, z, m: q(n, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m); dn = lambda n, x0, y0, x1, y1, z, m: q(n, [(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], m); D_ = K.d; SPLIT = 1.35      # (left of it the ceiling is black, right of it white)
    up('floor', -W, 0, W, D_, 0, floor); L_ = At(K, -W, 0, 90); F_ = At(K, 0, D_, 180); R_ = At(K, W, 0, 270); IN = At(K, 0, 0, 0)
    q('left', [(-W, 0, 0), (-W, D_, 0), (-W, D_, H), (-W, 0, H)], lant); q('far_l', [(-W, D_, 0), (SPLIT, D_, 0), (SPLIT, D_, H), (-W, D_, H)], lant); q('far_r', [(SPLIT, D_, 1.02), (W, D_, 1.02), (W, D_, H), (SPLIT, D_, H)], press); q('right', [(W, D_, 0), (W, 0, 0), (W, 0, H), (W, D_, H)], ochre)
    HW = [[(-6.12, 0.76), (-DX - 0.89, 0.76), (-DX - 0.89, 2.94), (-6.12, 2.94)], [(-DX + 0.89, 0.76), (6.12, 0.76), (6.12, 2.94), (-DX + 0.89, 2.94)]]
    X.plate(IN, 'front_in', [(-W, 0), (-DX - 0.85, 0), (-DX - 0.85, 2.94), (-DX + 0.85, 2.94), (-DX + 0.85, 0), (W, 0), (W, H), (-W, H)], HW, 0.0, nut); [X.band(IN, 'rev_in', h_, 0.0, 0.08, black, True) for h_ in HW]; X.band(IN, 'rev_in', [(-DX + 0.85, 0), (-DX + 0.85, 2.94), (-DX - 0.85, 2.94), (-DX - 0.85, 0)], 0.0, 0.08, black)
    for s, a, b in ((1, -6.12, -DX - 0.86), (1, -DX + 0.86, 6.12)): IN.box('ledge', a, -0.10, 0.74, b, 0.12, 0.78, nut, 0.005, 0)
    # the ceiling: boards on edge, side by side, black over the bar, white over the booths; a skylight over each side
    J_ = H - 0.24; S1, S2 = (-4.9, 5.6, -2.9, 9.8), (4.4, 4.2, 5.7, 7.4)
    for nm, x0, x1, (a0, b0, a1, b1), m in (('ceil_b', -W, SPLIT, S1, black), ('ceil_w', SPLIT, W, S2, white)): dn(nm, x0, 0, x1, b0, H, m); dn(nm, x0, b1, x1, D_, H, m); dn(nm, x0, b0, a0, b1, H, m); dn(nm, a1, b0, x1, b1, H, m)      # (what is left open there is open: one sees the sky, by day and by night)
    J = H - 0.24
    def joists(x0, x1, m, hole, pitch, w):      # they run from the street to the back, and stop at the skylight
        x = x0 + 0.10
        while x < x1 - 0.05:
            for a, b in ([(0.0, D_)] if not (hole[0] - w - 0.02 < x < hole[2] + 0.02) else [(0.0, hole[1] - 0.025), (hole[3] + 0.025, D_)]): A0.box('joist', x, a, J, x + w, b, H, m, 0.004, 1, (1, 0))
            x += pitch
    joists(-W, SPLIT, K.mat('wood_black', tint='#8a7a70'), S1, 0.27, 0.075); joists(SPLIT, W, K.mat('planks_white', tint='#e4e0d8'), S2, 0.30, 0.06)
    for (x0, y0, x1, y1), m in ((S1, K.paint('#d9d9d6', 0.8)), (S2, white)):
        up_ = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
        for a, b in up_: K.add('shaft', [(a[0], a[1], J - 0.02), (b[0], b[1], J - 0.02), (b[0], b[1], H + 0.30), (a[0], a[1], H + 0.30)], [(3, 2, 1, 0)], m); K.add('shaft_o', [(p[0] + 0.02 * (b[1] - a[1] > 0) - 0.02 * (b[1] - a[1] < 0), p[1] - 0.02 * (b[0] - a[0] > 0) + 0.02 * (b[0] - a[0] < 0), z) for p, z in ((a, J - 0.02), (b, J - 0.02), (b, H), (a, H))], [(0, 1, 2, 3)], m); u_ = 0.02 * (b[1] - a[1]) / math.dist(a, b); v_ = -0.02 * (b[0] - a[0]) / math.dist(a, b); K.add('shaft_b', [(a[0], a[1], J - 0.02), (b[0], b[1], J - 0.02), (b[0] + u_, b[1] + v_, J - 0.02), (a[0] + u_, a[1] + v_, J - 0.02)], [(0, 1, 2, 3)], m)
        n = 3      # (no glass in it: a pane in a room shows what the room mirrors in it, not what lies behind)
        X.front(K, lambda: A0.mesh('day', [(x0 - 0.4, y0 - 0.4, H + 0.36), (x0 - 0.4, y1 + 0.4, H + 0.36), (x1 + 0.4, y1 + 0.4, H + 0.36), (x1 + 0.4, y0 - 0.4, H + 0.36)], [(0, 1, 2, 3)], K.paint('#f4f6f8', 0.95), nor=[(0.02, 0.0, 1.0)] * 4, uv=[(0, 0), (0, 1), (1, 1), (1, 0)]))      # the town's house goes on above this ceiling: so a white sheet hangs there which belongs to the street and is lit as if it looked up. It is bright by day and dark by night, like the sky
        for i in range(1, n): A0.box('skybar', x0, y0 + (y1 - y0) * i / n - 0.02, H + 0.24, x1, y0 + (y1 - y0) * i / n + 0.02, H + 0.296, black, 0.002)
    P.beam(K, SPLIT - 0.12, 0, SPLIT + 0.12, D_, J - 0.22, H, nutd); [K.box('post', SPLIT - 0.07, y - 0.07, 0, SPLIT + 0.07, y + 0.07, J - 0.2, black, 0.006) for y in (4.35, 8.75)]; [K.block(SPLIT - 0.08, y - 0.08, SPLIT + 0.08, y + 0.08, 3.0) for y in (4.35, 8.75)]; P.beam(K, -W, 4.42, SPLIT - 0.12, 4.60, J - 0.16, J + 0.02, nutd); P.beam(K, -W, 11.0, SPLIT - 0.12, 11.18, J - 0.16, J + 0.02, nutd)
    for A, a0, a1 in ((L_, 0, D_), (F_, -W, SPLIT)): P.along(A, 'crown', a0, a1, J - 0.12, [[0, 0], [0, 0.03], [0.06, 0.05], [0.12, 0.05], [0.12, 0]], nutd); P.along(A, 'skirt', a0, a1, 0, [[0, 0.016], [0.13, 0.016], [0.14, 0.008], [0.14, 0]], nutd)

    # ============================================================= the old cabinet behind the bar
    def bottles(seed):      # ten bottles side by side: tall clear ones of tequila, squat ones, a painted one
        def f(A):
            R = __import__('random').Random(seed); G = [K.glass(c) for c in ('#f2efe4', '#f0dfae', '#e3bd72', '#d59a44', '#f6f5ef', '#7fa9b8', '#a8692a', '#5c8455')]; Lb = [K.paint(c, 0.6) for c in ('#f2ecd9', '#e9dcb8', '#29303a', '#a3382c', '#3c6a72', '#f4f2ea')]; Cp = [K.paint(c, 0.4) for c in ('#1c1a18', '#a98448', '#7d3a28', '#c9b48a')]
            for i in range(10):
                x = -0.46 + i * 0.102 + R.uniform(-.008, .008); q, h = R.uniform(0.033, 0.046), R.uniform(0.23, 0.33); s_ = h * R.uniform(0.52, 0.70); y = R.uniform(-.018, .018); A.turn('glass', [[q * 0.94, 0.0], [q, 0.008], [q, s_], [q * 0.70, s_ + 0.028], [0.014, s_ + 0.052], [0.013, h - 0.03]], x, y, 0, R.choice(G), 9, smooth=50); A.turn('label', [[q + 0.0008, s_ * 0.22], [q + 0.0008, s_ * R.uniform(0.55, 0.85)]], x, y, 0, R.choice(Lb), 9, smooth=50); A.turn('cap', [[0.015, h - 0.035], [0.016, h], [0.0, h]], x, y, 0, R.choice(Cp), 7)
        return f
    [own(K, 'cx_bottles%d' % i, bottles(5 + i)) for i in range(3)]
    CY, CB = 7.7, At(K, -W, 7.7, 90); cw, cd = 2.95, 0.55      # (its middle, half its width, its depth)
    CB.box('counter', -cw, -0.62, 0.10, cw, 0, 0.90, nutd, 0.004, 0); CB.box('toe', -cw + 0.02, -0.56, 0, cw - 0.02, 0, 0.10, black, 0); CB.box('counter_t', -cw - 0.02, -0.66, 0.90, cw + 0.02, 0, 0.94, stone, 0.005); K.block(-W, CY - cw, -W + 0.66, CY + cw, 3.2)
    for s in (-1, 1): P.panels(CB.at(s * (cw - 0.78), -0.62), -0.75, 0.75, 0.14, 0.86, nutd, 2, ((0.08, 0.92),), rail=0.06, raised=True, thick=0.012)
    CB.box('head', -cw - 0.03, -cd - 0.03, 3.02, cw + 0.03, 0, 3.16, nut, 0.006, 0); P.along(CB.at(0, -cd - 0.03), 'cornice', -cw - 0.03, cw + 0.03, 3.13, [[0, 0], [0, 0.02], [0.05, 0.05], [0.09, 0.10], [0.13, 0.11], [0.15, 0.11], [0.15, 0]], nut)
    for s in (-1, 1):
        # shelves of tequila, lit, and at the outer end a narrow cupboard with three pierced panels, on a bent foot
        a0, a1 = sorted((s * 1.24, s * 2.36)); o0, o1 = sorted((s * 2.36, s * cw))
        for x in (a0, a1): CB.box('side', x - 0.03, -cd, 1.36, x + 0.03, 0, 3.02, nut, 0.004, 2, (0, 0))
        CB.box('back', a0, -0.02, 1.36, a1, 0, 3.02, K.mat('wood_walnut', tint='#c69468'), 0); n = 3
        for i, z in enumerate((1.36, 1.86, 2.38)): CB.box('shelf', a0 + 0.03, -cd + 0.02, z, a1 - 0.03, 0, z + 0.035, nut, 0.004, 0); P.strip_light(CB, a0 + 0.08, a1 - 0.08, -0.12, z + 0.47, 330, 2700, n=1); CB.box('led', a0 + 0.05, -0.05, z + 0.475, a1 - 0.05, -0.035, z + 0.481, warm, 0); [CB.put('cx_bottles%d' % ((i + k + (s > 0)) % 3), (a0 + a1) / 2 + r.uniform(-.01, .01), -0.13 - 0.15 * k, z + 0.036, solid=False) for k in (0, 1, 2)]
        CB.box('cup', o0, -cd + 0.04, 1.36, o1, 0, 3.02, nut, 0.004, 2)
        for z0, z1 in ((1.42, 1.92), (1.96, 2.46), (2.50, 2.98)): CB.mold('cup_f', [(o1 - 0.05, -cd + 0.04, z0), (o1 - 0.05, -cd + 0.04, z1), (o0 + 0.05, -cd + 0.04, z1), (o0 + 0.05, -cd + 0.04, z0)], (0, -1, 0), [[0, 0], [0, 0.018], [0.05, 0.018], [0.055, 0.004]], nut, closed=True); CB.face('cup_g', o0 + 0.09, z0 + 0.04, o1 - 0.09, z1 - 0.04, -cd + 0.030, K.glow('#ffcf8c', 0.35)); CB.face('cup_p', o0 + 0.05, z0, o1 - 0.05, z1, -cd + 0.024, piercedk)
        CB.prism('foot', 0, [(-cd, 1.36), (0, 1.36), (0, 0.94), (-0.10, 0.94), (-0.13, 1.12), (-0.24, 1.26), (-cd, 1.30)], *(sorted((s * 1.21, s * cw))), nut, 0.004, 1)
    # its middle: an arch like a horseshoe, carved, copper in it, a niche on a column at each side
    n = 40; ro, ri, cz = 1.05, 0.80, 2.02; horse = lambda R, a0=-24: [(R * cs((a0 + (180 - 2 * a0) * i / n) * P.D2R), cz + R * 1.02 * sn((a0 + (180 - 2 * a0) * i / n) * P.D2R) * (1.0 + 0.05 * max(0, sn((a0 + (180 - 2 * a0) * i / n) * P.D2R)) ** 6)) for i in range(n + 1)]
    O, I = horse(ro), horse(ri); M_, C_ = horse(ri - 0.07), horse(ri - 0.24); foot = lambda Q, z: [(Q[0][0], z)] + Q + [(Q[-1][0], z)]
    CB.box('mid_b', -1.21, -0.16, 0.94, 1.21, 0, 3.02, nutd, 0); X.plate(CB, 'mid_f', [(-1.21, 0.94), (1.21, 0.94), (1.21, 3.02), (-1.21, 3.02)], [], -0.163, carve)
    def ring(name, A_, B_, y, m): k = len(A_); CB.mesh(name, [(x, y, z) for x, z in A_] + [(x, y, z) for x, z in B_], [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], m)
    ring('arch_f', foot(O, 1.36), foot(I, 1.36), -0.30, carve); X.band(CB, 'arch_o', foot(O, 1.36), -0.30, -0.16, nutd, out=True); X.band(CB, 'arch_i', foot(I, 1.36), -0.30, -0.18, nutd); ring('arch_m', foot(I, 1.36), foot(M_, 1.36), -0.225, nut)
    CB.mesh('copper', [(x, -0.185, z) for x, z in foot(M_, 1.36)], [tuple(range(len(M_) + 2))], copper); ring('copper_b', foot(M_, 1.36), foot(C_, 1.52), -0.200, K.mat('wall_pressed', tint='#b86a45', plain=1, size=0.22, metal=0.8, rough=0.7)); X.band(CB, 'copper_e', foot(C_, 1.52), -0.200, -0.185, copper)
    for s in (-1, 1):
        CB.turn('col', [[0.055, 1.02], [0.055, 1.06], [0.036, 1.09], [0.034, 1.62], [0.046, 1.66], [0.062, 1.72], [0.062, 1.76]], s * 1.02, -0.36, 0, nutd, 12); CB.turn('col', [[0.055, 1.02], [0.055, 1.06], [0.036, 1.09], [0.034, 1.62], [0.046, 1.66], [0.062, 1.72], [0.062, 1.76]], s * 0.86, -0.36, 0, nutd, 12); CB.box('capital', s * 0.78, -0.43, 1.76, s * 1.10, -0.16, 1.84, nutd, 0.006); CB.box('plinth', s * 0.76, -0.44, 0.94, s * 1.12, -0.16, 1.02, nutd, 0.006)
        CB.put('vase_brass_a', s * 0.62, -0.32, 0.94, s=0.62, solid=False)
    CB.box('sill', -0.78, -0.40, 1.27, 0.78, -0.16, 1.36, nutd, 0.008); K.lamp('panel', -W + 0.62, CY, 3.0, lm=1100, k=2800, w=0.10, d=1.6, aim=(-W + 0.10, CY, 1.9)); [K.lamp('spot', -W + 1.5, CY + s * 1.3, J_ - 0.14, lm=520, k=2700, deg=44, soft=0.7, r=0.03, aim=(-W + 0.2, CY + s * 0.85, 2.2)) for s in (-1, 1)]
    bulb = K.glow('#ffdca0', 14)
    for a in (28, 48, 68, 112, 132, 152): x, z = (ro + 0.10) * cs(a * P.D2R), cz + (ro + 0.08) * sn(a * P.D2R); z = min(z, 2.98); CB.pipe('arm', [(x, -0.16, z), (x, -0.36, z + 0.01)], 0.008, iron, 5, 1); CB.turn('sock', [[0.012, 0.0], [0.014, 0.05], [0.0, 0.052]], x, -0.33, z, iron, 8, 1); CB.turn('bulb', [[0.0, 0.05], [0.012, 0.056], [0.015, 0.072], [0.009, 0.092], [0.0, 0.102]], x, -0.33, z, bulb, 8, 1); (CB.lamp('bulb', x, -0.46, z, lm=60, k=2400, r=0.02) if a in (28, 68, 112, 152) else None)

    # ============================================================= the bar itself, a deep round that comes out of the wall
    BX, BY0, BY1 = -2.75, 4.95, 10.45; path = [(-W + 0.02, BY0), (BX, BY0), (BX, BY1), (-W + 0.02, BY1)]; W0 = X.way(path, 0.95, n=9); LEN = W0[-1][4]
    # the way runs with the guests on its right: o < 0 is toward them
    prof = [[0.42, 1.005], [0.42, 1.07], [-0.27, 1.075], [-0.30, 1.068], [-0.315, 1.045], [-0.315, 1.02], [-0.30, 0.998], [-0.26, 0.99], [0.02, 0.99]]; X.along(A0, 'bar_top', W0, prof, staves, sharp=40, turn=True); X.along(A0, 'bar_apron', W0, [[-0.03, 0.99], [-0.03, 0.90], [0.0, 0.89]], nut, turn=True); X.along(A0, 'bar_tile', W0, [[0.02, 0.89], [0.02, 0.24]], stars); X.along(A0, 'bar_low', W0, [[-0.02, 0.24], [-0.02, 0.10]], nut, turn=True); X.along(A0, 'bar_ledge', W0, [[0.02, 0.255], [-0.02, 0.24]], nut, turn=True); X.along(A0, 'bar_toe', W0, [[0.05, 0.10], [0.05, 0.0]], black)
    def onway(s, o=0.0):      # the point s along the bar, o to its left, and the heading out toward the guests
        i = next((i for i in range(len(W0) - 1) if W0[i + 1][4] >= s), len(W0) - 2); a, b = W0[i], W0[i + 1]; t = (s - a[4]) / max(1e-6, b[4] - a[4]); x, y, nx, ny = [a[k] + (b[k] - a[k]) * t for k in range(4)]; l = math.hypot(nx, ny); return x + nx / l * o, y + ny / l * o, math.degrees(math.atan2(-nx, -ny)) % 360
    m = round(LEN / 0.80)
    for i in range(m + 1): x, y, h = onway(min(LEN - 0.02, max(0.02, LEN * i / m))); At(K, x, y, h).box('bar_post', -0.075, -0.045, 0.10, 0.075, 0.05, 0.99, nut, 0.006, 2, (0, 0))
    X.along(A0, 'rail', W0, [[-0.175, 0.20], [-0.195, 0.185], [-0.215, 0.20], [-0.195, 0.22], [-0.175, 0.20]][::-1], brass, sharp=80); [(lambda x, y, h: At(K, x, y, h).pipe('arm', [(0, -0.02, 0.17), (0, -0.19, 0.20)], 0.010, brass, 6, 1))(*onway(LEN * (i + 0.5) / m)) for i in range(0, m, 2)]
    X.along(A0, 'bar_back', W0, [[0.40, 0.0], [0.40, 1.0]], steel); K.block(-W, BY0 - 0.10, BX + 0.0, BY0 + 0.40, 1.07); K.block(-W, BY1 - 0.40, BX, BY1 + 0.10, 1.07); K.block(BX - 0.40, BY0 + 0.2, BX + 0.10, BY1 - 0.2, 1.07)
    # inside it: a table with steps full of bottles, lit from under, and the pipe with the taps
    IS = At(K, -4.55, CY, 90); IS.box('isle', -1.35, -0.36, 0.08, 1.35, 0.36, 0.86, black, 0.004); IS.box('isle_t', -1.40, -0.41, 0.86, 1.40, 0.41, 0.90, stone, 0.005); K.block(-4.98, CY - 1.4, -4.12, CY + 1.4, 1.3)
    for i, (d, z) in enumerate(((0.30, 0.98), (0.19, 1.08), (0.08, 1.18))): IS.box('step', -1.05 + 0.08 * i, -d, 0.90, 1.05 - 0.08 * i, d, z, nut, 0.004, 0); [IS.put('cx_bottles%d' % ((i + (s > 0)) % 3), x, s * (d - 0.055), z, solid=False) for s in (-1, 1) for x in ((-0.52, 0.52) if i < 2 else (0.0,))]
    for s in (-1, 1): K.lamp('panel', -4.55 + s * 0.30, CY, 0.99, lm=260, k=2700, w=0.02, d=1.9, aim=(-4.55, CY, 1.5))
    TP = At(K, BX + 0.30 - 0.62, CY + 0.2, 90); chrome = K.paint('#d4d6d8', 0.14, 1.0, name='chrome'); TP.pipe('pipe', [(-0.85, 0, 1.0), (-0.85, 0, 1.18), (-0.78, 0, 1.27), (-0.68, 0, 1.29), (0.85, 0, 1.29)], 0.045, chrome, 12, 3); taps = [K.paint(c, 0.4) for c in ('#1b1a19', '#e9e4d8', '#c79a35', '#7a2a22', '#2d4a5e', '#d8d2c2', '#3c2a1e', '#e0a83a')]
    for i in range(9): x = -0.55 + i * 0.165; TP.pipe('spout', [(x, 0, 1.27), (x, -0.075, 1.26), (x, -0.085, 1.20)], 0.009, chrome, 6, 2); TP.turn('tap', [[0.008, 1.32], [0.011, 1.36], [0.020, 1.42], [0.024, 1.52], [0.018, 1.58], [0.0, 1.60]], x, -0.01, 0, taps[i % 8], 8)

    # ============================================================= stools, chairs, tables, booths
    leg = K.mat('wood_walnut', tint='#7a452e'); nail = K.paint('#d0a85c', 0.25, 1.0, name='nail')
    def stool(A):      # a shell that goes round from arm to arm, buttoned inside, brass nails along its rim; four walnut legs in brass shoes and a brass ring to put the feet on
        T = [i / 14 for i in range(15)]; ang = lambda t: (-118 + 236 * t) * P.D2R; hi = lambda t: 0.80 + 0.36 * max(0.0, cs(ang(t) * 0.76)) ** 1.25; rad = lambda t, z: (0.235 + 0.05 * (z - 0.70)) * (1.0 + 0.04 * cs(ang(t)))
        def wall_(o, flip, m, uv): Z = [0.0, 0.35, 0.7, 1.0]; V = [((rad(t, z) + o) * sn(ang(t)), (rad(t, z) + o) * cs(ang(t)) * 0.98 + 0.0, z) for t in T for z in [0.70 + (hi(t) - 0.70) * k for k in Z]]; k = len(Z); F = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(len(T) - 1) for j in range(k - 1)]; A.mesh('shell', V, [f if flip else f[::-1] for f in F], m, smooth=True, uv=[(ang(t) * 0.24 + 0.36, 0.70 + (hi(t) - 0.70) * z) for t in T for z in Z] if uv else None)
        wall_(0.0, True, redb, True); wall_(0.035, False, redb, True); rim = [((rad(t, hi(t)) + 0.0175) * sn(ang(t)), (rad(t, hi(t)) + 0.0175) * cs(ang(t)) * 0.98, hi(t) + 0.004) for t in T]; A.pipe('rim', rim, 0.0195, red, 7, 2)
        R_ = [((rad(t, hi(t)) + 0.037) * sn(ang(t)), (rad(t, hi(t)) + 0.037) * cs(ang(t)) * 0.98, hi(t) - 0.022) for t in [i / 38 for i in range(39)]]
        for x, y, z in R_: A.mesh('nail', [(x + dx * 0.0075, y + dy * 0.0075, z + dz * 0.0075) for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], nail, smooth=True, sharp=180)
        A.turn('seat', [[0.0, 0.655], [0.225, 0.655], [0.246, 0.675], [0.250, 0.715], [0.236, 0.745], [0.18, 0.762], [0.0, 0.768]], 0, -0.005, 0, red, 22)
        for sx in (-1, 1):
            for sy in (-1, 1): A.pipe('leg', [(sx * 0.215, sy * 0.205, 0.05), (sx * 0.125, sy * 0.12, 0.66)], [0.013, 0.021], leg, 8, 1); A.pipe('shoe', [(sx * 0.222, sy * 0.212, 0.0), (sx * 0.215, sy * 0.205, 0.05)], [0.011, 0.0145], brass, 8, 1)
        A.pipe('ring', [(0.205 * cs(a * P.D2R), 0.195 * sn(a * P.D2R), 0.27) for a in range(0, 360, 24)], 0.0115, brass, 6, 1, cyclic=True)
    own(K, 'cx_stool', stool, solid=[[-0.24, -0.22, 0.24, 0.26, 1.1]], seat=dict(x=0, y=-0.02, z=0.768))
    seats = [1.75 + i * 0.735 for i in range(1)] + [LEN / 2 + (i - 3) * 0.74 for i in range(7)] + [LEN - 0.95 - (1 - i) * 0.735 for i in range(2)]
    for i, s in enumerate(seats):
        x, y, h = onway(s, -0.62); px, py, _ = onway(s, -0.08); h2 = (h + 180) % 360; e = K.slack(x, y, h2, 0.03, 12); K.put('cx_stool', e[0], e[1], h=e[2]); K.mark('table', px, py, 1.075, id='b%d' % i, w=0.6, d=0.36); ax, ay, _ = onway(s, -1.22); K.mark('seat', x, y, 0.768, h2, table='b%d' % i, sort='stool', at=[round(ax, 3), round(ay, 3)], plate=[round(px, 3), round(py, 3)])
        if i % 3 != 1: K.put(('salt_pepper_glass', 'tw_rocks', 'succulent_one')[i % 3], *onway(s + 0.36, 0.05)[:2], 1.075, solid=False)
    for s in (LEN * 0.36, LEN * 0.63): x, y, h = onway(s, 0.22); K.put('straws', x, y, 1.075, solid=False); x, y, h = onway(s + 0.2, 0.24); K.put('shaker', x, y, 1.075, solid=False)
    top = K.mat('butcher_block', tint='#a9764c', coat=0.4, rough=0.7)
    def table(name, w, d, rr, foot=1):
        def f(A):
            X.slab(A, 'top', w, d, rr, 0.705, 0.75, top, 0.006, 5)
            for x in ((0,) if foot == 1 else (-w * 0.27, w * 0.27)): A.turn('post', [[0.036, 0.03], [0.036, 0.70]], x, 0, 0, iron, 10); [A.pipe('foot', [(x, 0, 0.05), (x + c * 0.29, s * 0.29, 0.018)], [0.024, 0.014], iron, 6, 1) for c, s in ((0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7))]; A.box('plate', x - 0.12, -0.12, 0.69, x + 0.12, 0.12, 0.705, iron, 0.002)
        own(K, name, f, solid=[[-w / 2, -d / 2, w / 2, d / 2, 0.75]])
    table('cx_t2', 0.70, 0.66, 0.02); table('cx_t4', 1.22, 0.76, 0.03, 2)
    def boothtable(A):      # a table top like a shield: broad and round toward the bench
        Q = [(0.52 * cs(t) * (1 + 0.10 * sn(t)), 0.60 * sn(t)) for t in [math.tau * i / 40 for i in range(40)]]; Q = [(math.copysign(abs(x) ** 0.80 * 0.62, x), math.copysign(abs(y / 0.6) ** 0.80 * 0.60, y)) for x, y in Q]; X.slab(A, 'top', 0, 0, 0, 0.705, 0.75, top, 0.007, P=Q); A.turn('post', [[0.045, 0.03], [0.045, 0.70]], 0, 0, 0, iron, 12); [A.pipe('foot', [(0, 0, 0.055), (c * 0.40, s * 0.40, 0.02)], [0.030, 0.018], iron, 6, 1) for c, s in ((0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7))]
    own(K, 'cx_booth', boothtable, solid=[[-0.48, -0.48, 0.48, 0.48, 0.75]])
    def laid(x, y, z, h, full=True):      # what stands before a guest: a glass, a napkin round the knife and fork
        c = D.to(x, y, h, 0.0); K.put('cutlery_set', c[0], c[1], z, h=(h + 200 + r.uniform(-25, 25)) % 360, solid=False); g = D.to(x, y, h, 0.12, 0.13); K.put('tw_tall', g[0], g[1], z, solid=False) if full else None
    def middle(x, y, z=0.751): K.put('salt_pepper_glass', x + 0.05, y + 0.02, z, h=r.uniform(0, 360), solid=False); K.put('succulent_one', x - 0.07, y - 0.02, z, s=0.72, solid=False)
    # round booths on the right, open to the room, before the screen of pierced copper
    SXR = 5.72; BC = 4.55
    for i, y in enumerate((3.05, 5.95, 8.85)):
        t = 'r%d' % i; hw = 1.28; P0 = [(BC - 0.62, y - hw), (SXR - 0.16, y - hw), (SXR - 0.16, y + hw), (BC - 0.62, y + hw)]; X.bench(A0, P0, 1.05, brickb, brick, nutd, black, high=1.12, every=1.0, n=8, deep=0.62, ends=(True, True)); K.block(BC + 0.55, y - hw, SXR - 0.1, y + hw, 1.1); [K.block(BC - 0.62, y + s * hw - (0.0 if s < 0 else 0.55), BC + 0.6, y + s * hw + (0.55 if s < 0 else 0.0), 1.1) for s in (-1, 1)]
        K.put('cx_booth', BC - 0.10, y, h=180); K.mark('table', BC - 0.10, y, 0.75, id=t, r=0.55); middle(BC - 0.10, y)
        for dx, dy, h, px, py in ((-0.25, -0.88, 0, -0.22, -0.30), (0.42, -0.72, 324, 0.12, -0.24), (0.80, 0.0, 270, 0.26, 0.0), (0.42, 0.72, 216, 0.12, 0.24), (-0.25, 0.88, 180, -0.22, 0.30)): K.mark('seat', BC + dx, y + dy, 0.47, h, table=t, sort='booth', at=[round(BC - 0.95, 3), round(y + (0.62 if dy > 0 else -0.62), 3)], plate=[round(BC - 0.10 + px, 3), round(y + py, 3)]); laid(BC - 0.10 + px * 1.05, y + py * 1.05, 0.751, h, dy != 0)
        def shade(A): prof = [[0.045, 0.10], [0.05, 0.03], [0.09, 0.0], [0.165, -0.035], [0.170, -0.045]]; A.turn('shade', prof[::-1], 0, 0, 0, K.paint('#6f8796', 0.35, coat=0.5), 20); A.turn('shade_in', [[0.046, 0.02], [0.088, -0.006], [0.168, -0.046]], 0, 0, 0, K.paint('#e8e4da', 0.4), 20); A.turn('neck', [[0.03, 0.09], [0.034, 0.15], [0.02, 0.17]], 0, 0, 0, iron, 12); A.turn('jar', [[0.0, -0.17], [0.035, -0.165], [0.048, -0.12], [0.040, -0.05], [0.03, -0.02]], 0, 0, 0, glass, 12); A.turn('bulb', [[0.0, -0.125], [0.016, -0.115], [0.022, -0.09], [0.012, -0.05]], 0, 0, 0, bulb, 10)
        own(K, 'cx_shade', shade); K.put('cx_shade', BC, y, 2.02, solid=False); K.pipe('chain', [(BC, y, 2.18), (BC, y, J)], 0.006, iron, 5, res=1); K.lamp('bulb', BC, y, 1.93, lm=420, k=2500, r=0.05)
    for y0, y1 in ((1.62, 4.46), (4.54, 7.36), (7.44, 10.26)): q('screen', [(SXR, y1, 1.24), (SXR, y0, 1.24), (SXR, y0, 2.55), (SXR, y1, 2.55)], pierced)
    for y in (1.58, 4.50, 7.40, 10.30): K.box('spost', SXR - 0.05, y - 0.05, 0, SXR + 0.05, y + 0.05, J, black, 0.004)
    for z in (1.20, 2.55): K.box('srail', SXR - 0.03, 1.6, z, SXR + 0.03, 10.3, z + 0.045, black, 0.003)
    K.box('sledge', SXR - 0.20, 1.55, 1.10, SXR + 0.14, 10.33, 1.14, nut, 0.005); K.box('sbase', SXR - 0.03, 1.6, 0, SXR + 0.03, 10.3, 1.10, nutd); K.wall([(SXR, 1.55), (SXR, 10.33)]); blue = K.paint('#3f86a8', 0.4)
    for y in (1.95, 4.50, 7.40, 9.95): K.put('plant_small_c', SXR - 0.10, y, 1.14, s=1.25, solid=False)
    for y in (3.05, 5.95, 8.85): K.lamp('spot', SXR + 0.5, y, J - 0.05, lm=520, k=2700, deg=70, soft=0.8, r=0.03, aim=(W, y, 1.6))
    # the far wall on the right: boards of walnut below, pressed red above, two arched mirrors with lead in them, tables along it
    F2 = At(K, (SPLIT + W) / 2, D_, 180); hw = (W - SPLIT) / 2; P.beads(F2, -hw, hw, 0.0, 1.0, nut, 0.14, 0.0, 0.004, 0.02); F2.box('cap', -hw, -0.055, 0.985, hw, 0, 1.03, nut, 0.006, 0); P.along(F2, 'skirt', -hw, hw, 0, [[0, 0.034], [0.12, 0.034], [0.13, 0.02]], nutd)
    lead = K.paint('#8f9296', 0.35, 0.8); mir = K.paint('#dfe3e4', 0.03, 1.0, name='mirror')
    def arched(A):      # an arched looking glass in walnut, lead lines in it: a ring, a smaller ring in that, bars
        O = X.gate(-0.39, 0.39, 1.05, 0.385, 0.0, 10); I = X.gate(-0.315, 0.315, 0.965, 0.31, 0.075, 10); k = len(O); A.mesh('frame', [(x, -0.045, z) for x, z in O] + [(x, -0.045, z) for x, z in I], [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)] + [(k - 1, 0, k, 2 * k - 1)], nut); X.band(A, 'frame_o', O, -0.045, 0.0, nut, True, True); X.band(A, 'frame_i', I, -0.045, -0.012, nut, True); A.mesh('pane', [(x, -0.012, z) for x, z in I], [tuple(range(k))], mir); L = lambda *p: A.pipe('lead', [(x, -0.015, z) for x, z in p], 0.0045, lead, 4, 1)
        L(*[(0.245 * cs(a * P.D2R), 0.54 + 0.245 * sn(a * P.D2R)) for a in range(-60, 241, 15)]); L(*[(0.13 * cs(a * P.D2R), 0.58 + 0.13 * sn(a * P.D2R)) for a in range(0, 361, 24)]); [L((x, 0.08), (x, z)) for x, z in ((-0.13, 0.45), (0.13, 0.45), (0, 0.45), (-0.0, 0.45))]; L((-0.31, 0.33), (-0.17, 0.33)); L((0.31, 0.33), (0.17, 0.33)); L((-0.31, 0.62), (-0.24, 0.62)); L((0.31, 0.62), (0.24, 0.62)); L((0, 0.71), (0, 0.96))
    own(K, 'cx_arched', arched); [K.put('cx_arched', x, D_ - 0.002, 1.32, h=180, solid=False) for x in (2.75, 5.25)]; K.mark('mirror', 2.75, D_ - 0.016, 1.84, 180, w=0.6, hh=0.86)
    honey = dict(tint='#d9a04a')
    for i, x in enumerate((2.15, 3.45, 4.75, 6.02)):
        t = 'f%d' % i; K.put('cx_t2', x, D_ - 0.42, h=0); K.mark('table', x, D_ - 0.42, 0.75, id=t, w=0.70, d=0.66); middle(x, D_ - 0.20)
        D.seat(K, 'chair_curve', x, D_ - 0.75, 0, t, 0.22, by=0.03, deg=7, plate=0.18, at=[x, D_ - 1.62]); laid(x, D_ - 0.57, 0.751, 0)
    # by the window: a bench of black buttoned leather along the left wall and its tables, two tables for four by the glass
    X.bench(A0, [(-W + 0.03, 0.50), (-W + 0.03, 2.95)][::-1], 0, blkb, blk, nutd, black, high=1.05, every=0.9, n=4); K.block(-W, 0.5, -W + 0.6, 2.95, 1.0); L_.box('b_cap', 0.47, -0.16, 1.06, 2.98, 0, 1.10, nutd, 0.005, 0)
    for i, y in enumerate((1.10, 2.25)): t = 'l%d' % i; K.put('cx_t2', -W + 0.98, y, h=90); K.mark('table', -W + 0.98, y, 0.75, id=t, w=0.66, d=0.70); K.mark('seat', -W + 0.42, y, 0.46, 90, table=t, sort='bench', at=[round(-W + 1.62, 3), round(y + (0.62 if i else -0.60), 3)], plate=[round(-W + 0.80, 3), y]); D.seat(K, 'chair_curve', -W + 1.31, y, 270, t, 0.22, by=0.03, deg=7, plate=0.18, at=[-W + 2.15, y]); laid(-W + 0.80, y, 0.751, 90); laid(-W + 1.13, y, 0.751, 270); middle(-W + 0.97, y + 0.2)
    for i, (x, y) in enumerate(((-2.75, 1.45),)):
        t = 'w%d' % i
        K.put('cx_t4', x, y); K.mark('table', x, y, 0.75, id=t, w=1.22, d=0.76); middle(x, y)
        for s in (-1, 1):
            for dx in (-0.31, 0.31): D.seat(K, 'chair_curve', x + dx, y + s * 0.38, 180 if s > 0 else 0, t, 0.22, by=0.03, deg=8, plate=0.18, at=[x + dx * 2.9, y + s * 0.62]); laid(x + dx, y + s * 0.20, 0.751, 180 if s > 0 else 0)

    # ============================================================= walls: mirrors, screens, round lamps, the niche with the painted cloth
    def ribbed(A):      # a dome of ribbed glass on the wall, warm
        n = 28; prof = [(0.112, 0.0), (0.112, 0.02), (0.100, 0.055), (0.072, 0.088), (0.036, 0.104), (0.0, 0.108)]; V = [((q + (0.0035 if i % 2 else 0) * (q > 0.03)) * cs(math.tau * i / n), -y, (q + (0.0035 if i % 2 else 0) * (q > 0.03)) * sn(math.tau * i / n)) for q, y in prof for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]; o = A.mesh('dome', V, F, cream, smooth=True, tone=[0.42 + 0.58 * math.exp(-(q / 0.055) ** 2) for q, y in prof for i in range(n)]); A.turn('rose', [[0.122, 0.0], [0.122, 0.008], [0.112, 0.012]], 0, 0, 0, brass, 24, 1)
    own(K, 'cx_ribbed', ribbed)
    for x, y, h, z in ((-W, 0.35, 90, 1.95), (-W, 3.55, 90, 1.95), (-W, 11.25, 90, 1.95), (-4.55, D_, 180, 1.95), (-2.1, D_, 180, 1.95), (0.55, D_, 180, 1.95), (W, 11.6, 270, 1.95)): K.put('cx_ribbed', x, y, z, h=h, solid=False); e = D.to(x, y, h, 0.16); K.lamp('bulb', e[0], e[1], z, lm=330, k=2450, r=0.09)
    def framed(A, a, c, w, hh, what): A.mold('frame', [(a + w / 2, 0, c - hh / 2), (a + w / 2, 0, c + hh / 2), (a - w / 2, 0, c + hh / 2), (a - w / 2, 0, c - hh / 2)], (0, -1, 0), [[0.0, 0.0], [0.0, 0.05], [-0.10, 0.03], [-0.11, 0.0]], nut, closed=True); A.face('in', a - w / 2, c - hh / 2, a + w / 2, c + hh / 2, -0.012, what)
    framed(L_, 1.70, 1.82, 1.5, 0.95, mir); K.mark('mirror', -W + 0.014, 1.70, 1.82, 90, w=1.5, hh=0.95)
    framed(F_, -3.3, 2.05, 1.22, 0.70, black); F_.pic('screen', -3.3, 2.05, 1.18, 0.66, -0.016, 0.3, 0.9)
    # a niche at the far left: cloth painted in turquoise and gold behind black carved wood
    N_ = At(K, -5.75, D_, 180); N_.box('n_f', -0.75, -0.10, 0.85, 0.75, 0, 2.75, nutd, 0.005); N_.pic('art1', 0, 1.88, 1.22, 1.50, -0.104, 0.7, 0.12); bk = K.mat('wall_pressed', tint='#1a1919', plain=1, size=0.30); N_.box('n_low', -0.75, -0.14, 0.72, 0.75, 0, 1.12, black, 0.006); N_.face('n_carve', -0.72, 0.75, 0.72, 1.10, -0.1405, bk); [N_.box('n_side', s * 0.75, -0.14, 1.12, s * 0.62, 0, 2.70, black, 0.006, 2) for s in (-1, 1)]; [N_.face('n_carve', min(s * 0.745, s * 0.625), 1.12, max(s * 0.745, s * 0.625), 2.68, -0.1405, bk) for s in (-1, 1)]; N_.box('n_top', -0.80, -0.16, 2.66, 0.80, 0, 2.80, black, 0.008); K.lamp('spot', -5.75, D_ - 1.0, J - 0.06, lm=620, k=2900, deg=55, soft=0.7, r=0.03, aim=(-5.75, D_, 1.8))
    D.door(K, -0.65, D_ - 0.004, 180, leaf=nutd, frame=nut, metal=iron, sign=K.slot('art5', 0.15, 0.15)); K.put('exit_sign', 0.95, D_ - 0.012, 2.72, h=180, solid=False)
    HS = At(K, -0.85, 1.35, 180);      # where one is received, near the door
    HS.box('host', -0.42, -0.22, 0.08, 0.42, 0.22, 1.04, nut, 0.006, 2); HS.box('host_f', -0.36, -0.228, 0.16, 0.36, -0.22, 0.96, stars, 0); HS.box('host_t', -0.46, -0.26, 1.04, 0.46, 0.26, 1.085, staves, 0.007); HS.box('host_b', -0.40, -0.20, 0, 0.40, 0.20, 0.08, black, 0); K.block(-1.31, 1.09, -0.39, 1.61, 1.08); K.put('menu_stack', -1.0, 1.38, 1.085, h=10, solid=False); K.put('candle_lamp', -0.55, 1.42, 1.085, solid=False); K.lamp('bulb', -0.55, 1.42, 1.27, lm=70, k=2500, r=0.03)
    # small tables high between the posts: a shelf along the beam, seats on both sides
    K.box('high_t', SPLIT - 0.32, 5.0, 1.03, SPLIT + 0.32, 8.1, 1.08, staves, 0.007); [K.box('high_l', SPLIT - 0.04, y - 0.04, 0, SPLIT + 0.04, y + 0.04, 1.03, iron) for y in (5.4, 7.7)]; [K.box('high_f', SPLIT - 0.25, y - 0.04, 0, SPLIT + 0.25, y + 0.04, 0.03, iron, 0.003) for y in (5.4, 7.7)]; K.block(SPLIT - 0.32, 5.0, SPLIT + 0.32, 8.1, 1.08)
    for i, y in enumerate((5.45, 6.55, 7.65)):
        t = 'h%d' % i; K.mark('table', SPLIT, y, 1.08, id=t, w=0.62, d=0.8)
        for s in (-1, 1): x = SPLIT + s * 0.60; e = K.slack(x, y, 270 if s > 0 else 90, 0.03, 10); K.put('cx_stool', e[0], e[1], h=e[2]); K.mark('seat', x, y, 0.768, 270 if s > 0 else 90, table=t, sort='stool', at=[round(x + s * 0.52, 3), y], plate=[round(SPLIT + s * 0.13, 3), y])
        middle(SPLIT, y + 0.45, 1.081) if i < 2 else None

    # ============================================================= lamps, no two kinds alike
    def beads(A):      # a hoop of iron, under it strings of dark beads in rings, every ring lower and narrower; a flame of glass at the end of many
        dark = K.paint('#5a241c', 0.22, coat=0.6); A.turn('rim', [[0.55, 0.0], [0.565, 0.0], [0.565, 0.115], [0.55, 0.115], [0.55, 0.0]], 0, 0, 0, K.paint('#6b6258', 0.6, 0.3), 40); oct_ = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)); F8 = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
        for k in range(9):
            q = 0.54 - k * 0.064; z = -0.02 - k * 0.066; n = max(6, round(q * 92)); A.pipe('ring', [(q * cs(math.tau * i / 24), q * sn(math.tau * i / 24), z + 0.03) for i in range(24)], 0.004, iron, 4, 1, cyclic=True) if k % 2 == 0 else None
            for i in range(n):
                a = math.tau * (i + 0.5 * (k % 2)) / n; x, y = q * cs(a), q * sn(a); A.mesh('bead', [(x + dx * 0.0165, y + dy * 0.0165, z + dz * 0.035) for dx, dy, dz in oct_], F8, dark, smooth=True, sharp=180)
                if i % 4 == 0: A.mesh('flame', [(x + dx * 0.008, y + dy * 0.008, z - 0.042 + dz * 0.016) for dx, dy, dz in oct_], F8, bulb, smooth=True, sharp=180)
        for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1)): A.pipe('strut', [(0.555 * c, 0.555 * s, 0.11), (0, 0, 0.46)], 0.010, iron, 5, 1)
    own(K, 'cx_beads', beads); K.put('cx_beads', -3.9, 7.7, 2.62, s=1.12, solid=False).visible_shadow = False; K.pipe('rod', [(-3.9, 7.7, 3.10), (-3.9, 7.7, H - 0.02)], 0.009, iron, 6, res=1); [K.lamp('bulb', -3.9 + 0.3 * cs(a), 7.7 + 0.3 * sn(a), 2.42, lm=330, k=2400, r=0.06) for a in (0.5, 2.6, 4.7)]
    def bell(A):      # a great bell of cream glass with a pierced band of iron round its foot
        prof = [[0.055, 0.60], [0.13, 0.585], [0.185, 0.52], [0.235, 0.38], [0.275, 0.20], [0.300, 0.04]]; A.K.tone(A.turn('shade', prof[::-1], 0, 0, 0, cream, 28), lambda x, y, z: 0.55 + 0.45 * math.exp(-((z - 0.22) / 0.20) ** 2)); A.mesh('bottom', [(0.300 * cs(math.tau * i / 28), 0.300 * sn(math.tau * i / 28), 0.04) for i in range(28)], [tuple(reversed(range(28)))], cream)
        n = 36; V = [((0.316 - 0.010 * j) * cs(math.tau * i / n), (0.316 - 0.010 * j) * sn(math.tau * i / n), 0.0 + 0.11 * j) for j in (0, 1) for i in range(n + 1)]; A.mesh('girdle', V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], K.mat('metal_pierced', tint='#2a2724', alpha=1, two=1, size=0.22, id='girdle'), smooth=True, uv=[(2.0 * i / n, 0.11 * j) for j in (0, 1) for i in range(n + 1)])
        for z, q in ((-0.004, 0.318), (0.108, 0.308)): A.turn('rim', [[q, z], [q + 0.008, z], [q + 0.008, z + 0.014], [q, z + 0.014], [q, z]], 0, 0, 0, iron, 32)
        for k in range(6): a = math.tau * k / 6; A.pipe('rib', [(0.308 * cs(a), 0.308 * sn(a), 0.10), (0.245 * cs(a), 0.245 * sn(a), 0.38), (0.15 * cs(a), 0.15 * sn(a), 0.60), (0.05 * cs(a), 0.05 * sn(a), 0.66)], 0.007, iron, 5, 2)
        A.turn('cap', [[0.17, 0.585], [0.10, 0.63], [0.06, 0.66], [0.05, 0.72], [0.0, 0.73]], 0, 0, 0, iron, 20)
    own(K, 'cx_bell', bell)
    for x, y, z, s in ((-1.05, 4.0, 2.24, 1.0), (-1.2, 11.35, 2.34, 0.86), (-3.6, 2.4, 2.34, 0.80)): K.put('cx_bell', x, y, z, s=s, solid=False).visible_shadow = False; K.pipe('rod', [(x, y, z + 0.72 * s), (x, y, J)], 0.008, iron, 6, res=1); K.lamp('bulb', x, y, z + 0.24 * s, lm=900 * s, k=2500, r=0.16 * s)
    spots = [(-5.2, 5.9, -W + 0.5, 6.0, 1.5), (-5.2, 9.5, -W + 0.5, 9.4, 1.5), (-1.7, 6.2, -2.7, 6.2, 1.0), (-1.7, 7.7, -2.7, 7.7, 1.0), (-1.7, 9.2, -2.7, 9.2, 1.0), (-4.4, 4.2, -4.4, 4.9, 1.0), (-4.4, 11.3, -4.4, 10.5, 1.0), (0.4, 6.4, 1.35, 6.4, 1.0), (-5.2, 1.6, -5.75, 1.6, 0.75), (-5.2, 3.2, -5.75, 3.2, 0.75), (-0.8, 0.9, -0.85, 1.35, 1.0), (DX, 1.2, DX, 1.6, 0.0), (2.75, D_ - 1.5, 2.75, D_, 1.7), (5.25, D_ - 1.5, 5.25, D_, 1.7), (4.0, D_ - 1.5, 4.0, D_, 1.4), (3.05, 1.0, 3.05, 1.05, 0.75)]
    for x, y, ax, ay, az in spots: K.put('spot_ceiling', x, y, J, solid=False); K.lamp('spot', x, y, J - 0.14, lm=520, k=2700, deg=50, soft=0.7, r=0.025, aim=(ax, ay, az))
    for x, y in ((2.3, 2.9), (2.3, 5.95), (2.3, 9.0), (2.6, 11.2), (5.0, 11.2)): K.lamp('spot', x, y, J - 0.05, lm=430, k=2900, deg=74, soft=0.8, r=0.03); K.put('spot_ceiling', x, y, J, solid=False)

    for x0, y0, x1, y1, lm in ((*S1, 1000), (*S2, 500)): K.lamp('panel', (x0 + x1) / 2, (y0 + y1) / 2, H + 0.25, lm=lm, k=5200, w=x1 - x0 - 0.1, d=y1 - y0 - 0.1)      # what comes in by the skylights
    # a little light from nowhere, as in every photograph that was exposed long enough for the dark corners
    for x, y, z, lm, w, d, up_ in ((-2.6, 6.6, 1.9, 900, 7.5, 11.5, 1), (4.0, 6.6, 1.9, 500, 5.0, 11.0, 1), (-2.6, 6.6, 3.2, 500, 7.5, 11.5, 0)): K.lamp('panel', x, y, z, lm=lm, k=2800, w=w, d=d, aim=(x, y, 5.0 if up_ else 0.0))

    # ---- the small things
    D.fittings(K, [('extinguisher', -1.55, D_, 180, 0.95), ('switch', 0.25, D_, 180, 1.14, 2), ('thermostat', 0.25, D_, 180, 1.5), ('fire_alarm', W, 12.4, 270, 1.2), ('outlet', W, 1.0, 270)], [('sprinkler', -4.6, 2.4, J), ('sprinkler', -0.6, 6.0, J), ('sprinkler', -0.6, 9.8, J), ('sprinkler', 3.2, 4.5, J), ('sprinkler', 3.2, 9.6, J), ('camera', 0.4, 10.4, J), ('speaker', -5.6, 12.2, J), ('speaker', 5.8, 12.4, J)])

    # ---- who stands and walks where
    K.wall([(DX + 0.52, 0), (W, 0), (W, D_), (-W, D_), (-W, 0), (DX - 0.52, 0)]); way = lambda *p, **k: K.mark('way', 0, 0, pts=[list(q) for q in p], **k)
    way((DX, 0.4), (0.75, 1.9), (-0.55, 3.6), (-1.05, 5.2), (-0.75, 6.6), (-0.75, 7.6), (-0.75, 8.6), (-0.75, 10.6), (-1.6, 11.75), (-4.6, 11.9), (-6.1, 11.9)); way((0.75, 1.9), (2.55, 2.35), (2.85, 3.4), (2.85, 5.9), (2.85, 8.8), (2.85, 10.6), (4.4, 10.95), (6.2, 11.2)); way((2.85, 10.6), (0.6, 10.7), (-0.75, 10.6)); way((-0.55, 3.6), (-2.4, 3.42), (-4.4, 3.40), (-4.45, 2.0), (-4.45, 0.85)); way((-4.4, 3.40), (-5.75, 3.45)); way((0.75, 1.9), (-0.85, 2.75), (-2.4, 3.42)); way((0.75, 1.9), (2.6, 1.0), (4.4, 0.9)); way((-0.75, 10.6), (-0.55, 12.4)); way((2.85, 10.6), (3.4, 11.4)); way((-0.75, 6.6), (0.15, 6.55)); way((-1.05, 5.2), (-0.1, 5.42)); way((-0.75, 7.6), (0.0, 7.65)); way((2.55, 2.35), (3.3, 2.5)); way((0.6, 10.7), (1.7, 11.35)); way((-0.85, 2.75), (-0.86, 2.2)); way((-0.85, 2.75), (-1.62, 2.42))
    way((-4.4, 3.40), (-5.6, 5.0), (-5.6, 6.0), (-5.6, 7.7), (-5.6, 9.4), (-3.55, 9.4), (-3.5, 7.7), (-3.55, 6.0), (-5.6, 6.0), staff=1)
    K.mark('stand', -0.85, 1.95, h=180, role='host'); K.mark('stand', -3.55, 6.6, h=90, role='bartender'); K.mark('stand', -3.55, 8.9, h=90, role='bartender'); K.mark('stand', -5.6, 7.2, h=270, role='bartender'); K.mark('stand', -0.55, 12.0, h=180, role='server'); K.mark('order', -0.10, 1.35, 1.085, 270, at=[-0.75, 1.35]); K.mark('idle', 1.6, 0.75, h=300, role='queue', n=3); K.mark('idle', -1.35, 5.3, h=270, role='bar')

    K.cam('door', (0.0, -10.5, 1.65), (0.0, 0, 2.55), 25); K.cam('street', (-7.6, -6.6, 1.7), (1.6, 0, 2.0), 24); K.cam('bar', (0.35, 3.0, 1.62), (-5.0, 8.6, 1.62), 26); K.cam('back', (-1.9, 7.7, 1.62), (-W, 7.7, 1.85), 24); K.cam('booth', (1.55, 5.95, 1.45), (5.7, 5.95, 1.45), 22); K.cam('red', (3.2, 10.2, 1.5), (3.9, D_, 1.5), 24); K.cam('in', (0.95, 0.5, 1.62), (-0.6, 9.0, 1.45), 19); K.cam('far', (0.4, 12.4, 1.6), (0.2, 1.0, 1.4), 20)
