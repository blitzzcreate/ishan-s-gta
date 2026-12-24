# A family jeweler of the northwest behind a golden arch, after a photograph: a floor of honey oak, glass cases in thin black frames on bases of dark brown, and before them, as the first thing one sees, two thick slabs of golden wood with their natural edge that carry four black boxes of glass;
# at the back an old street in sepia with two lamps before it, panels of pale wood with two small lit niches, a corner in deep blue with a tall lit screen, on the right a taupe block behind a grid of brass rods with two upright lamps, and white shell chairs at the cases. The arch is not in the middle of the front: it is what one looks through, so all this stands behind it.
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('ben_bridge_jeweler', 12.2, 3.6, 23, [-5.2, -0.6]); H = ROOM['h']; LOOKS = [dict(id='arch', suits=['jeweler'], seat='#efe8dc', wood='#a8763f', nameInk='#f4efe4')]
SIZES = dict(chair_shell=(0.59, 0.50, 0.78), tablet_stand=(0.26, 0.2, 0.34), orchid=(0.3, 0.3, 0.6), mirror_table=(0.24, 0.16, 0.38), stool_counter=(0.46, 0.48, 0.92))


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); brown = C.dye(K, 'wood_oak', '#4a3a31', rough=0.85); m = C.mats(K, body=brown, trim=K.paint('#1a1a1c', 0.40, 0.4, name='black_frame'), deck=C.dye(K, 'plush', '#f6f2ea'), wall=K.paint('#d9cbb6', 0.62, name='wall'), taupe=K.paint('#6c6055', 0.55, name='taupe'), mauve=C.dye(K, 'linen', '#b9a3a0'), navy=K.paint('#16264a', 0.5, name='navy'), brass=K.paint('#c79a4b', 0.26, 1.0, name='brass'), gold=C.dye(K, 'wood_slab', '#e2ab5e', rough=0.8), edge=C.dye(K, 'wood_oak', '#a86a2c', rough=1.0, bump=1.5), oak=C.dye(K, 'wood_floor', '#e2b06a', rough=0.75), cream=K.paint('#efe6d6', 0.7, name='cream'))
    ST.shell(K, Q['P'], m['oak'], {1: m['taupe'], 2: m['mauve'], 3: m['wall'], 4: m['wall'], 5: m['wall']}, m['cream'], [i for i in range(len(Q['P'])) if i], H, m['taupe'], 0.12)
    slabs(K, m); edge(K, m, f); back(K, m, f); over(K, m, f); marks(K); C.finish(K, 0.06, staff=('#1f242e', '#1f242e'), light=1.4)
    K.cam('a', (-4.6, -5.4, 1.62), (-1.5, 5.4, 1.30), 25); K.cam('b', (-6.2, 1.2, 1.62), (1.6, 8.4, 1.2), 21); K.cam('c', (6.4, 7.6, 1.62), (-3.0, 3.2, 1.0), 21); K.cam('d', (-2.6, 6.1, 1.62), (-3.0, 12.2, 1.45), 23)


def slab(K, m, x, y, w, d, h, seed):      # a thick board of golden wood standing on its long side, its upper edge as the tree grew
    import random
    r = random.Random(seed); ph = [r.uniform(0, 6) for _ in range(3)]; n = 14; top = lambda t: h + 0.030 * math.sin(3.1 * t + ph[0]) + 0.014 * math.sin(7.7 * t + ph[1]) + 0.05 * (abs(2 * t - 1) ** 5); A = At(K, x, y, 180); T = [(-w / 2 + w * i / n, top(i / n)) for i in range(n + 1)]
    for b, s in ((-d / 2, 1), (d / 2, -1)): V = [(-w / 2, b, 0), (w / 2, b, 0)] + [(a, b, z) for a, z in reversed(T)]; A.mesh('slab', V, [tuple(range(len(V))) if s > 0 else tuple(reversed(range(len(V))))], m['gold'], grain=0)
    V = [(a, b, z) for a, z in T for b in (-d / 2, d / 2)]; A.mesh('live', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m['edge'], smooth=True); [A.quad('end', [(q, -s * d / 2, 0), (q, s * d / 2, 0), (q, s * d / 2, top((q + w / 2) / w)), (q, -s * d / 2, top((q + w / 2) / w))], m['edge']) for q, s in ((w / 2, 1), (-w / 2, -1))]


def slabs(K, m):
    for i, (x, y, w) in enumerate(((-3.95, 2.70, 1.62), (-2.36, 3.30, 1.50))):
        slab(K, m, x, y, w, 0.11, 1.10, 3 + i); K.block(x - w / 2, y - 0.50, x + w / 2, y + 0.50, 1.1)
        for s, h in ((-1, 180), (1, 0)):      # on both sides of it hangs a black box of glass
            B = At(K, x, y + s * 0.056, h).at(0, -0.42); zb = C.case(B, -0.54, 0.54, m, None, z=1.03, deep=0.42, glass=0.30, body='none', lm=320, solid=False); B.box('shoe', -0.54, 0, zb - 0.09, 0.54, 0.42, zb - 0.022, m['trim'], 0.003, 0); C.lay(B, (['show_bust_stones', 'show_bust_tear', 'show_bangles'], ['show_bust_layers', 'show_ears', 'show_bust'], ['show_bust_pearls', 'show_cuffs', 'show_bust_low'], ['show_bust', 'show_hoops', 'show_bangles'])[i * 2 + (s > 0)], -0.50, 0.50, 0.26, zb + 0.001, (C.GOLD, C.SILVER)[i]); C.goods(B, 'B%d%d' % (i, s > 0), -0.46, 0.46, 0.10, zb + 0.001, C.trinkets(i * 3 + s, 5, 0.8))
        At(K, x, y, 180).box('foot', -w / 2 + 0.12, -0.36, 0, w / 2 - 0.12, 0.36, 0.03, m['trim'], 0.004)
    A = At(K, -3.14, 4.28, 180); C.cube(A, 0, 0, 0.62, 0.50, 1.02, 1.62, m, lm=380); A.box('base', -0.31, -0.25, 0, 0.31, 0.25, 1.02, m['body'], 0.004, 2); A.put('show_bust_stones', 0, 0.02, 1.021, solid=False, tint=C.GOLD); A.block(-0.31, -0.25, 0.31, 0.25, 1.6)


def edge(K, m, f):      # the cases that go round, on dark bases; those who serve stand behind them
    kw = dict(z=1.00, deep=0.58, glass=0.24, toe=0.10); C.run(At(K, 0, 8.75, 180), -6.9, -2.5, m, 'L', 1.5, 0, 1.0, clerk_at=1.0, **kw); C.run(At(K, 0, 8.75, 180), -1.3, 1.25, m, 'N', 1.3, 2, 1.4, clerk_at=0.95, **kw)
    B = S.wall_at(K, (1.75, 7.9), (3.0, 6.75)); C.run(B, 0.0, 1.70, m, 'R', 1.7, 4, 1.2, clerk_at=0.95, **kw); C.run(At(K, 0, 6.35, 180), 3.35, 6.35, m, 'E', 1.5, 1, 1.2, clerk_at=0.95, **kw)
    for x, y, h in ((-5.43, 8.15, 2), (-3.97, 8.12, 356), (4.85, 5.74, 0), (6.45, 5.72, 4)): K.put('chair_shell', x, y, h=h)
    A = At(K, -5.55, 2.05, 200); C.case(A, -0.62, 0.62, m, ['show_watches', 'show_cones', 'show_watches_b'], z=1.0, deep=0.50, glass=0.22, body='legs', lm=300); A.put('mirror_table', -0.36, 0.26, 1.001, solid=False)
    for i, (x, w) in enumerate(((3.1, 1.5), (4.75, 1.5))): C.case(At(K, 0, 2.95, 180), x - w / 2, x + w / 2, m, C.LOW[i * 2 + 1], tint=(C.SILVER, C.GOLD)[i], **kw); C.case(At(K, 0, 2.95 + 1.16, 0), -x - w / 2, -x + w / 2, m, C.LOW[i * 2], tint=(C.GOLD, C.SILVER)[i], **kw)


def street(w=600, h=520):      # an old street in brown on cream for the wall at the back: a row of houses with shop windows and awnings running away to the right, a clock on a post, wires, a few hats
    from PIL import Image, ImageDraw, ImageFilter
    import random
    s, r = 2, random.Random(4); im = Image.new('RGB', (w * s, h * s), (214, 176, 158)); g = ImageDraw.Draw(im); q = lambda *p: [(x * s, y * s) for x, y in p]; vx, vy = 560, 330; T = lambda x, y: (x, y); dark, mid, soft, pale = (74, 36, 26), (118, 66, 50), (158, 104, 86), (232, 204, 188)
    for y in range(h * s): g.line([(0, y), (w * s, y)], fill=tuple(int(a + (b - a) * y / (h * s)) for a, b in zip((226, 192, 176), (188, 140, 122))))
    at = lambda t, y0: (20 + (vx - 20) * t, y0 + (vy - y0) * t)      # t: how far along the street toward its end
    t0 = 0.0
    for i, (t1, top) in enumerate(((0.30, -40), (0.50, 40), (0.66, -10), (0.78, 60), (0.88, 30))):
        a, b, c, d = at(t0, top), at(t1, top), at(t1, 455), at(t0, 455); g.polygon(q(a, b, c, d), fill=(mid, soft, dark, mid, soft)[i]); n = 4 - (i > 1) - (i > 3)
        for k in range(n):
            u, v = t0 + (t1 - t0) * (k + 0.22) / n, t0 + (t1 - t0) * (k + 0.78) / n
            for y in range(3): y0 = top + 46 + y * 92; g.polygon(q(at(u, y0), at(v, y0), at(v, y0 + 58), at(u, y0 + 58)), fill=(dark if i != 2 else (48, 24, 18))); g.line(q(at(u, y0 + 29), at(v, y0 + 29)), fill=pale, width=s)
        g.polygon(q(at(t0, 330), at(t1, 330), at(t1, 352), at(t0 - 0.02, 366)), fill=(pale, dark, pale, mid, pale)[i]); g.polygon(q(at(t0 + 0.01, 368), at(t1 - 0.01, 368), at(t1 - 0.01, 446), at(t0 + 0.01, 446)), fill=(50, 26, 20)); t0 = t1 + 0.004
    g.polygon(q((0, 470), at(0.9, 455), (600, 380), (600, 520), (0, 520)), fill=(176, 130, 112)); [g.line(q((0, 500 + i * 12), (vx, vy + 8)), fill=(120, 76, 62), width=s) for i in (0, 1)]; g.line(q((452, 470), (452, 250)), fill=dark, width=5 * s); g.ellipse([428 * s, 206 * s, 476 * s, 254 * s], fill=pale, outline=dark, width=5 * s); g.line(q((452, 230), (452, 214)), fill=dark, width=3 * s); g.line(q((452, 230), (464, 236)), fill=dark, width=3 * s)
    for i in range(9): x, y = r.uniform(180, 520), r.uniform(440, 486); k = (y - 400) / 60; g.ellipse([(x - 7 * k) * s, (y - 58 * k) * s, (x + 7 * k) * s, (y - 44 * k) * s], fill=dark); g.polygon(q((x - 9 * k, y - 44 * k), (x + 9 * k, y - 44 * k), (x + 11 * k, y), (x - 11 * k, y)), fill=dark); g.line(q((x - 11 * k, y - 57 * k), (x + 11 * k, y - 57 * k)), fill=dark, width=int(3 * s * k))
    return im.filter(ImageFilter.GaussianBlur(1.6)).resize((w, h), Image.LANCZOS)


def back(K, m, f):
    B = C.side(K, Q, 2); at = lambda x: x + 8.08      # (the far wall: x of the room -> along it)
    g = S.picture(K, 'bb_street', street(), 0.7, fine=(460, 50)); B.quad('mural', [(at(-8.0), -0.006, 0.12), (at(-4.96), -0.006, 0.12), (at(-4.96), -0.006, 2.95), (at(-8.0), -0.006, 2.95)], g, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for x0, x1 in ((-4.90, -3.30), (-3.26, -1.66)): B.box('panel', at(x0), -0.05, 0.12, at(x1), 0, 2.95, m['mauve'], 0.004, 2)
    for x, L_ in ((-3.95, ['show_bust_layers']), (-2.72, ['show_bust_stones'])): C.niche(B, at(x), 1.62, 0.44, 0.92, m, m['trim'], b=-0.05, shelves=(0.46,), show=(['show_cones', 'show_box'], L_), tint=C.GOLD, lm=140)
    B.box('blue', at(-1.60), -0.06, 0.0, at(2.1), 0, H, m['navy'], 0.003, 2); B.box('head', at(-4.92), -0.10, 2.95, at(-1.60), 0, H, m['navy'], 0.003, 0); C.screen(B, at(1.25), 1.62, 1.20, 2.55, m, -0.06, K.glow('#bfe0ff', 1.6), m['navy']); C.name(B, at(-3.0), 3.22, 2.4, 0.36, -0.112); K.lamp('panel', 1.25, 11.6, 1.7, lm=1500, k=5600, w=1.2, d=2.3, aim=(1.0, 7.0, 1.0)); [C.framed(B, at(x), 1.72, 0.46, 0.62, m, m['navy'], b=-0.06, pic=p, deep=0.02) for x, p in ((-1.05, 'ad:rings'), (-0.35, 'ad:watch'))]
    for x in (-6.9, -6.25): K.pipe('cord', [(x, 11.55, 2.2), (x, 11.55, H)], 0.003, m['brass'], 5, res=1); A = At(K, x, 11.55); A.turn('dome', [[0.0, 2.22], [0.05, 2.215], [0.13, 2.16], [0.155, 2.08], [0.145, 2.08], [0.0, 2.10]][::-1], 0, 0, 0, m['white'], 20); A.turn('lens', [[0.0, 2.075], [0.142, 2.076]], 0, 0, 0, m['lens'], 16); K.lamp('spot', x, 11.55, 2.06, lm=420, k=2800, deg=120, soft=0.8, r=0.08)
    D = At(K, 2.45, 9.5, 180); D.box('block', 0, 0, 0, 4.72, 2.7, H, m['taupe'], 0.004, 2); D.block(0, 0, 4.72, 2.7, H)      # (the taupe block on the right: brass rods before its two sides, two upright lamps)
    for a0, a1, E in ((0.0, 3.2, D), (-2.6, 0.0, At(K, 2.45, 9.5, 270))):
        n = 4 if a1 > 1 else 3; [E.pipe('rod', [(a0 + (a1 - a0) * i / (n - 1), -0.10, 0.0), (a0 + (a1 - a0) * i / (n - 1), -0.10, H)], 0.013, m['brass'], 8, 1) for i in range(n)]; [E.pipe('rod', [(a0, -0.10, z), (a1, -0.10, z)], 0.013, m['brass'], 8, 1) for z in (1.28, 2.30, 3.25)]
    for a in (0.62, 1.70): D.box('lamp', a - 0.030, -0.13, 1.95, a + 0.030, -0.075, 2.62, K.glow('#ffe6bf', 3.2), 0.02); D.lamp('bulb', a, -0.30, 2.28, lm=420, k=2800, r=0.12)
    R = C.side(K, Q, 1); L = R.long; [C.framed(R, L - y, 1.60, w, h, m, m['brass'], pic=p, deep=0.03) for y, w, h, p in ((2.3, 0.9, 1.2, 'ad:pearls'), (5.0, 0.86, 1.75, 'mirror'))]; P.door(R, L - 8.6, L - 7.7, 2.2, m['taupe'], m['brass'], frame=m['taupe'], rows=((0.04, 0.97),)); P.exit_sign(R, f, L - 8.15, 2.45)
    for x, y in ((-5.85, 0.85), (0.15, 0.80)): C.column(K, x, y, 0.62, 0.50, H, m['taupe'])
    A = At(K, -5.85, 1.12, 0); A.turn('disc', [[0.0, 0.0], [0.17, 0.0], [0.17, 0.02], [0.0, 0.02]], 0.0, -0.03, 1.62, m['cream'], 28, 1)


def over(K, m, f):
    T = At(K, -2.9, 0, 180); pts = [(-2.6, 1.6), (2.0, 1.6), (2.8, 2.4), (2.8, 5.9), (2.1, 6.6), (-2.2, 6.6), (-2.9, 5.9), (-2.9, 2.0)]; n = len(pts); z = 3.12; T.mesh('raft', [(*p, z) for p in pts] + [(*p, z + 0.16) for p in pts], [tuple(reversed(range(n)))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m['cream']); q = [(x * 0.88, 4.1 + (y - 4.1) * 0.86) for x, y in pts]; T.mesh('raft_field', [(*p, z - 0.002) for p in q], [tuple(reversed(range(n)))], m['taupe']); [K.lamp('panel', x - 2.9, y, z + 0.20, lm=1100, k=2700, w=w, d=d, aim=(x - 2.9, y, H + 1)) for x, y, w, d in ((0, 1.8, 4.2, 0.05), (0, 6.4, 4.2, 0.05), (-2.7, 4.1, 0.05, 3.4), (2.6, 4.1, 0.05, 3.4))]
    C.cans(K, [(x - 2.9, y) for x in (-2.0, -0.7, 0.7, 2.0) for y in (2.6, 4.1, 5.6)], z, m, 2400, 2800, 44); C.cans(K, [(-5.9, 7.9), (-4.0, 7.9), (-2.0, 7.9), (0.0, 7.9), (-6.2, 10.2), (-3.4, 10.2), (-0.8, 10.2), (1.3, 10.0), (1.5, 1.5), (3.1, 3.4), (4.8, 3.4), (3.1, 1.4), (5.6, 1.4), (6.4, 3.4), (1.7, 5.4), (3.6, 5.4), (5.4, 5.4), (3.9, 7.9), (5.8, 7.9), (-5.9, 0.9), (-2.9, 0.6)], H, m, 620, 2900, 66)
    [P.sprinkler(K, f, x, y, H) for x, y in ((-5.9, 4.8), (1.2, 3.4), (-4.4, 9.4), (4.4, 7.0))]; P.camera(K, f, 0.8, 0.5, H); P.smoke(K, f, 0.6, 7.0, H)


def marks(K):
    C.ways(K, [(-2.9, 0), (-2.6, 1.5), (-0.7, 2.4), (-0.6, 4.6), (-1.3, 6.0), (-3.4, 6.4), (-5.5, 6.4), (-5.6, 4.2), (-4.3, 4.2), (-3.4, 5.0), (-3.4, 6.4)], [(-1.3, 6.0), (0.3, 7.2), (-2.6, 7.4), (-3.4, 6.4)], [(-0.6, 4.6), (1.7, 4.6), (2.9, 5.1), (4.9, 5.1), (6.3, 4.4), (6.3, 2.2), (3.9, 2.0), (1.5, 2.2), (-0.7, 2.4)]); C.staff_way(K, [(-7.2, 10.1), (-2.5, 10.1), (1.3, 10.1), (1.9, 9.2)], [(-1.9, 10.1), (-1.9, 8.2)], [(3.4, 7.9), (6.4, 7.9)]); C.pay(K, At(K, 0, 8.75, 180), -0.1, 1.0, 1.0); C.clerk(K, 0.9, 1.6, 230)
    for x, y, h in ((-5.0, 5.2, 80), (-0.3, 5.4, 250), (2.0, 3.2, 100), (-3.0, 7.3, 0)): K.mark('idle', x, y, 0, h, role='stand')
