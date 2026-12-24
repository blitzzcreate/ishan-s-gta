# An optician of the friendly, bookish kind, after photographs of the store in the mall: a floor of terrazzo tiles laid cornerwise in cream and gray, bookcases of pale oak with glasses in rows on lit white shelves, blue and red books on top and drawers with brass knobs below, tall mirrors between them;
# two rows of white glass balls over a line of walnut tables with marble tops and brass feet; toward the back the store grows narrower between light blue walls with a poster on each, and at the far end a wall painted with two large merry figures. A pillar of bare concrete stands right behind the window.
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import parts as P, stores as ST, cases as C, fronts as S
from parts import At
ROOM, Q = C.begin('warby_parker', 14.8, 3.5, 11, [-3.30, -1.45]); W, D, H = 3.855, 14.8, 3.5; Y2, X2 = 10.6, 3.2
Q = dict(Q, P=[[-W, 0.0], [W, 0.0], [W, Y2], [X2, Y2], [X2, D], [-X2, D], [-X2, Y2], [-W, Y2]]); ROOM['outline'] = Q['P']      # (toward the back the store is narrower: the rooms where eyes are tested lie on both sides of it)
LOOKS = [dict(id='warby', suits=['optician'], nameInk='#1f2f45', letters=0)]
SIZES = dict(tablet_stand=(0.26, 0.2, 0.34), mirror_table=(0.24, 0.16, 0.38), glasses_case_row=(0.5, 0.18, 0.08), books_stack=(0.24, 0.18, 0.12))
Y0, Y1, X = 4.15, 6.10, 1.86      # the two blocks of bookcases that stand out into the room: from where to where, and how far from the middle
ZS = [0.985 + 0.121 * i for i in range(10)]


def build(K):
    f = P.fixtures(K); P.ghosts(K, SIZES); r = K.rnd; oak = C.dye(K, 'wood_oak', '#dcae76', rough=0.85); m = C.mats(K, body=oak, trim=K.paint('#c39a55', 0.26, 1.0, name='brass'), wall=K.paint('#f3f1ec', 0.62, name='wall'), sky=K.paint('#4b9ccb', 0.55, name='sky'), walnut=C.dye(K, 'wood_walnut', '#74492f', rough=0.8), marble=K.mat('marble_white', rough=0.6), blue=[K.paint(c, 0.6) for c in ('#3f8dbd', '#357fb0', '#4a9acb', '#2f6f9f')], navy=[K.paint(c, 0.6) for c in ('#26365a', '#2f4470', '#1f2c4b')], red=[K.paint(c, 0.6) for c in ('#c4452f', '#b83a28', '#d4553d')])
    cream, gray = C.dye(K, 'terrazzo', '#ece4d4', rough=0.5, size=0.22), C.dye(K, 'terrazzo', '#a9a7a3', rough=0.5, size=0.22); C.checker(K, Q, 0.62, cream, gray); ST.D.sheet(K, 'ceil', Q['P'], [], lambda u, v: (u, v, H), m['white'], (0, 0, -1))
    S7 = [C.side(K, Q, i) for i in range(1, 8)]; R, B, L = S7[2], S7[3], S7[4]      # the walls one after the other; of those at the back the right one, the far one, the left one
    for A in S7: A.face('wall', 0, 0, A.long, H, 0, m['sky'] if A in (R, L) else m['wall']); K.wall([A.xy(0, 0), A.xy(A.long, 0)]); P.along(A, 'skirt', 0, A.long, 0, P.SKIRT, m['wall'])
    T = At(K); T.box('soffit', -W, 0.0, 3.30, W, 4.0, H, m['wall'], 0)
    cases(K, m, r); blocks(K, m, r); tables(K, m, r); far(K, m, L, R, B, f); C.column(K, 2.50, 1.75, 0.50, 0.50, 3.30, C.dye(K, 'concrete_wall', '#a3957f', rough=1.0)); overhead(K, m, f); marks(K); C.finish(K, staff=('#44709c', '#2b2f3a'))
    K.cam('a', (0.0, -2.9, 1.95), (0.25, 6.0, 1.72), 24); K.cam('b', (-2.3, 0.9, 1.62), (1.0, 7.0, 1.30), 21); K.cam('c', (0.9, 2.3, 1.6), (-3.2, 3.5, 1.30), 22); K.cam('d', (-1.1, 13.6, 1.62), (0.9, 2.0, 1.4), 21); K.cam('e', (0.0, 8.7, 1.6), (0.0, 14.8, 1.75), 24)


def bay(K, A, a0, a1, m, r, books, id=None, first=0, mirror=False):      # one bookcase, its face at b = 0 and 0.36 deep: drawers, ten lit shelves, books; or a tall mirror in the same frame
    o = m['body']; d = 0.36; [A.box('post', x, 0, 0, x + 0.045, d, 2.64, o, 0.003, 2) for x in (a0, a1 - 0.045)]; A.box('foot', a0, -0.012, 0, a1, d, 0.115, o, 0.004, 0); A.box('crown', a0, -0.035, 2.60, a1, d, 2.76, o, 0.006, 0); x0, x1 = a0 + 0.045, a1 - 0.045
    if mirror:
        A.box('board', x0, 0.02, 0.115, x1, d, 0.30, o, 0.002, 0); A.face('mirror', x0, 0.30, x1, 2.60, 0.03, m['mirror']); v = A.p((x0 + x1) / 2, 0.028, 1.45); K.mark('mirror', v.x, v.y, v.z, A.deg(180), w=round(x1 - x0, 3), hh=2.3); return
    C.drawers(A, x0, x1, 0.565, 0.85, 0.02, m, o, 3); [A.box('panel', x0 + 0.0015, 0.002, 0.12 + 0.222 * j, x1 - 0.0015, 0.02, 0.12 + 0.222 * (j + 1) - 0.003, o, 0.002, 0) for j in range(2)]; A.box('sill', x0, -0.006, 0.85, x1, 0.16, 0.875, o, 0.002, 0); A.face('light', x0, 0.875, x1, 2.12, 0.14, m['shine']); C.rows_of(A, x0, x1, ZS, m, 0.11, 0.139, first=first, real=4 if id else None, id=id); A.box('rail', x0, 0.0, 2.12, x1, d, 2.17, o, 0.003, 0); A.face('back', x0, 2.17, x1, 2.60, 0.30, m['white']); P.books(A, x0 + 0.01, x1 - 0.01, 2.17, 0.20, books, r, b=0.30, lean=0.0, high=(0.215, 0.235)); v = A.p((x0 + x1) / 2, -0.05, 1.5); t = A.p((x0 + x1) / 2, -2.0, 1.1); K.lamp('panel', *v, lm=560, k=4000, w=1.0, d=1.1, aim=tuple(t))


def cases(K, m, r):      # along the left wall, before the first block
    n, y1, w = 2, Y0, 1.16; F = At(K, -W + 0.36, 0, 90)      # (a = the room's y)
    for i in range(n): bay(K, F, y1 - (n - i) * w, y1 - (n - 1 - i) * w, m, r, m['blue'] if i % 2 else m['navy'], 'L%d' % i, i * 2)
    K.block(-W, y1 - n * w, -W + 0.36, y1, 2.76); F.box('end', y1 - n * w - 0.02, 0, 0, y1 - n * w, 0.36, 2.76, m['body'], 0.003, 2)


def blocks(K, m, r):
    for s in (-1, 1):
        F = At(K, 0, Y0, 180); x0, x1 = (-W, -X) if s < 0 else (X, W); edge = x1 if s < 0 else x0; mid = x1 - 0.66 if s < 0 else x0 + 0.66
        if s < 0: bay(K, F, x0 + 0.36, mid, m, r, m['blue'], 'F0', 5); bay(K, F, mid, x1, m, r, None, mirror=True)
        else: bay(K, F, x0, mid, m, r, None, mirror=True); bay(K, F, mid, x1, m, r, m['blue'], 'F1', 9)
        G = At(K, edge, 0, 90 if s < 0 else 270); a = lambda y: y if s < 0 else -y; q = [Y0 + 0.36, Y0 + 1.155, Y1]
        for i in range(2): u, v = sorted((a(q[i]), a(q[i + 1]))); bay(K, G, u, v, m, r, m['red'] if i == 0 else m['navy'], ('G' if s < 0 else 'H') + str(i), 3 + i * 4 + (s > 0))
        K.box('core', x0 if s < 0 else x0 + 0.36, Y0 + 0.36, 0, x1 - 0.36 if s < 0 else x1, Y1, 2.76, m['wall'], 0.004); K.box('lid', x0, Y0, 2.76, x1, Y1, 2.78, m['wall']); K.block(x0, Y0, x1, Y1, 2.78)


def tables(K, m, r):
    T = At(K)
    for i, (y, w, d) in enumerate(((3.50, 1.26, 1.00), (7.40, 1.74, 1.20), (10.30, 2.00, 1.20))):      # (each longer than the one before)
        C.table(T, 0, y, w, d, 0.94, m['marble'], m['walnut'], 0.05, 0.075, m['trim'], m['trim'], 0.10); T.box('box', w / 2 - 0.56, y - d / 2 + 0.10, 0.60, w / 2 - 0.12, y + 0.10, 0.79, m['walnut'], 0.004, 0); T.box('tray', -0.17, y - 0.10, 0.941, 0.17, y + 0.10, 0.955, m['black'], 0.003); K.put('mirror_table', 0.15 - w / 2, y + 0.12, 0.941, h=180, solid=False)
        for s, h in ((-1, 180), (1, 0)): A = At(K, 0, y + s * d / 2, h); n = 2 + (i > 0); C.goods(A, 'T%d%d' % (i, s > 0), w / 2 - 0.06 - 0.21 * n, w / 2 - 0.06, 0.17, 0.941, C.specs(i * 4 + (s > 0) * 3, n, sun=i == 1), sort='table', stand=0.40)
    y = 12.95; C.table(T, 0, y, 2.30, 0.80, 0.94, m['marble'], m['walnut'], 0.05, 0.075, m['trim'], m['trim'], 0.10); A = At(K, 0, y - 0.40, 180); C.pay(K, A, 0.55, 0.94, 1.25); K.put('glasses_case_row', -0.62, y + 0.05, 0.941, h=180, solid=False); K.put('books_stack', -0.98, y - 0.12, 0.941, h=160, solid=False)


def mural(w=640, h=460):      # two large merry figures for the far wall, both in glasses, painted flat in a few colors: a tall red cat with a blue cap and a round pink bird
    from PIL import Image, ImageDraw
    s = 3; im = Image.new('RGB', (w * s, h * s), (243, 241, 236)); g = ImageDraw.Draw(im); q = lambda *p: [(x * s, y * s) for x, y in p]; E = lambda x, y, a, b, c: g.ellipse([(x - a) * s, (y - b) * s, (x + a) * s, (y + b) * s], fill=c); red, blue, sky, yel, pink, ink, cream = (206, 62, 44), (38, 84, 158), (74, 156, 203), (240, 178, 52), (240, 150, 176), (30, 32, 44), (250, 243, 226)
    def specs(x, y, r, d, c): [(g.ellipse([(x + k * d - r) * s, (y - r) * s, (x + k * d + r) * s, (y + r) * s], fill=cream, outline=c, width=7 * s), E(x + k * d + 4, y + 3, 7, 9, ink)) for k in (-1, 1)]; g.line(q((x - d + r - 2, y - 3), (x + d - r + 2, y - 3)), fill=c, width=6 * s)
    g.polygon(q((92, 452), (100, 236), (84, 130), (120, 168), (196, 168), (232, 130), (218, 236), (232, 452)), fill=red); E(158, 214, 66, 58, red); g.polygon(q((84, 130), (120, 168), (104, 186)), fill=(170, 44, 32)); g.polygon(q((232, 130), (196, 168), (212, 186)), fill=(170, 44, 32)); specs(158, 206, 25, 32, ink); g.polygon(q((151, 236), (167, 236), (159, 245)), fill=ink); g.arc([(140 * s), (238 * s), (160 * s), (258 * s)], 10, 170, fill=ink, width=4 * s); g.arc([(158 * s), (238 * s), (178 * s), (258 * s)], 10, 170, fill=ink, width=4 * s)
    g.pieslice([(92 * s), (92 * s), (226 * s), (226 * s)], 190, 352, fill=blue); g.polygon(q((206, 150), (270, 140), (262, 160), (214, 168)), fill=blue); [g.line(q((112 + i * 26, 300), (124 + i * 26, 330), (112 + i * 26, 360)), fill=yel, width=9 * s, joint='curve') for i in range(4)]; g.polygon(q((60, 300), (100, 270), (104, 330), (72, 372)), fill=yel); g.line(q((230, 330), (276, 300), (262, 246)), fill=red, width=24 * s, joint='curve'); E(262, 240, 17, 17, red); g.rectangle([112 * s, 384 * s, 214 * s, 398 * s], fill=cream); g.rectangle([112 * s, 412 * s, 214 * s, 426 * s], fill=cream)
    E(462, 322, 104, 124, pink); E(462, 176, 74, 70, pink); g.polygon(q((520, 172), (580, 190), (518, 206)), fill=yel); specs(470, 166, 24, 31, blue); g.polygon(q((404, 128), (436, 60), (462, 112), (494, 52), (512, 118)), fill=red); g.pieslice([(368 * s), (246 * s), (492 * s), (420 * s)], 96, 268, fill=sky); [E(478 + 26 * (i % 3), 300 + 34 * (i // 3), 9, 9, cream) for i in range(9)]; [g.line(q((x, 440), (x, 458)), fill=yel, width=12 * s) for x in (436, 492)]; E(330, 96, 40, 40, yel); [g.line(q((330 + 52 * math.cos(a), 96 + 52 * math.sin(a)), (330 + 68 * math.cos(a), 96 + 68 * math.sin(a))), fill=yel, width=8 * s) for a in (math.pi * k / 5 for k in range(10))]; return im.resize((w, h), Image.LANCZOS)


def far(K, m, L, R, B, f):
    a = B.long / 2; g = S.picture(K, 'warby_wall', mural(), 0.7, fine=(576, 62)); B.quad('mural', [(a - 1.60, -0.006, 0.95), (a + 1.60, -0.006, 0.95), (a + 1.60, -0.006, 3.25), (a - 1.60, -0.006, 3.25)], g, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for u, h in ((-2.70, 'r'), (2.22, 'l')): P.door(B, a + u - 0.44, a + u + 0.44, 2.25, m['wall'], f['steel'], frame=m['wall'], hinge=h, rows=((0.02, 0.98),))
    C.column(K, 2.44, 13.5, 0.36, 0.36, H, m['wall'])
    for A, slot, c in ((L, 'ad:red', '#c4452f'), (R, 'ad:tortoise', '#1c1d22')): C.framed(A, A.long / 2, 1.77, 0.80, 1.20, m, K.paint(c, 0.5), wide=0.05, deep=0.035, pic=slot)      # light blue side walls, a poster on each
    for x, h, y in ((-W, 90, 7.9), (W, 270, -7.9)): C.framed(At(K, x, 0, h), y, 1.38, 0.95, 1.95, m, m['body'], pic='mirror', wide=0.05, deep=0.04)
    P.exit_sign(B, f, a - 2.70, 2.45); P.switch(B, f, a - 2.05, 1.12, 2)


def overhead(K, m, f):
    C.globes(K, [(s * 0.76, 1.95 + 1.55 * i) for i in range(8) for s in (-1, 1)], 2.58, H, m, 0.15, 330, 3300); C.cans(K, [(x, y) for y in (1.2, 3.4) for x in (-2.7, -0.9, 0.9, 2.7)], 3.30, m, 900, 3500, 78)
    [C.heads(K, (s * 1.5, 9.8), (s * 1.5, 13.6), H - 0.04, [(0.30, (s * X2, 11.7, 1.7), 0.9), (0.65, (s * X2, 13.2, 1.7), 0.9), (0.95, (s * 0.9, D, 1.9), 1.1)], m, 1300, 3500, 40) for s in (-1, 1)]
    [P.sprinkler(K, f, x, y, z) for x, y, z in ((-2.0, 2.2, 3.3), (2.0, 5.6, H), (0, 9.0, H), (0, 13.4, H))]; P.smoke(K, f, 0.6, 6.2, H); P.camera(K, f, 3.4, 0.5, 3.3); P.vent(C.side(K, Q, 1), f, 3.0, 3.1, 0.7, 0.2)


def marks(K):
    a, b = -2.35, 1.22; C.ways(K, [(a, 0.0), (a, 1.6), (-1.25, 2.6), (-1.25, 6.0), (-1.45, 8.4), (-1.5, 11.6), (0.55, 12.0)], [(a, 1.6), (0.0, 2.1), (b, 2.6), (b, 6.0), (1.45, 8.4), (1.5, 11.6), (0.55, 12.0)], [(a, 1.6), (-2.6, 2.6), (-2.5, 3.5)], [(b, 2.6), (2.6, 2.7), (2.7, 3.4)], [(-1.45, 8.4), (-2.9, 8.2)], [(1.45, 8.4), (2.9, 8.2)], [(-1.45, 8.4), (0, 8.75), (1.45, 8.4)], [(1.5, 11.6), (2.55, 11.9)], [(0.55, 12.0), (0.55, 12.2)])
    C.staff_way(K, [(1.5, 11.6), (1.75, 12.6), (1.6, 14.1), (0.55, 14.1)], [(1.6, 14.1), (2.1, 14.35)]); C.clerk(K, -1.1, 6.6, 200)
    for x, y, h in ((-2.5, 2.9, 270), (2.75, 3.3, 0), (-1.5, 9.0, 60), (2.6, 11.8, 180)): K.mark('idle', x, y, 0, h, role='stand')
